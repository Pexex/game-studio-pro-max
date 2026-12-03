import copy
import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_budget import paths, report, reserve_many
from tools.studio_checkpoint import digest
from tools.studio_mcp import Hub
from tools.studio_native_catalog import snapshot
from tools.studio_runtime import plan_wave, reserve_wave, result_preview, settle_result, status
from tools.studio_tasks import create, read, task_path, transition


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        self.first = self.task("gameplay-programmer", "src/player.gd", 80)
        directory, self.budget_path, self.ledger, _ = paths(self.vault, self.project)
        directory.mkdir()
        self.budget = dict(schema_version=1, project_tokens=30000, task_tokens=12000,
                           role_tokens=20000, owner_attempt_tokens=4000, review_attempt_tokens=3000,
                           project_review_reserve=6000, task_review_reserve=3000, max_attempts_per_phase=3)
        self.budget_path.write_text(json.dumps(self.budget), encoding="utf-8")
        self.catalog = snapshot("codex", "operator-picker", [{"model": "fixture", "effort": "low"}])
        self.policy = {"host": "codex", "pairs": [dict(model="fixture", effort="low", tier=4,
            effort_rank=1, cost_rank=1, available=True, authorized=True, included=True)]}

    def task(self, role, path, priority=50, start=True):
        plan = dict(task="Fixture", acceptance="Evidence", owner=role, reviewer="qa-engineer",
                    status="proposed", cost_policy="free-only", approval_required=True,
                    context_paths=["core/agents/"+role+".md", "core/agents/qa-engineer.md"],
                    parallel_safe=True, read_paths=["src/types.gd"], write_paths=[path],
                    priority=priority)
        task = create(self.vault, self.project, plan)["id"]
        (task_path(self.vault, self.project, task).parent.parent / "State.md").write_text("Fixture", encoding="utf-8")
        transition(self.vault, self.project, task, "approve", "executive-producer", "fixture")
        if start:
            transition(self.vault, self.project, task, "start", role, "fixture")
        return task

    def request(self, *tasks):
        return {"host": "codex", "tasks": [dict(task_id=t, complexity="standard", risk="low",
                                              required_notes=["State.md"]) for t in tasks or (self.first,)]}

    def plan(self, *tasks):
        return plan_wave(self.vault, self.project, self.request(*tasks),
                         catalog=self.catalog, policy=self.policy)

    def reserve(self, bundle, **kwargs):
        return reserve_wave(self.vault, self.project, bundle, **(dict(actor="executive-producer",
                            confirm_sha256=bundle["wave_sha256"], catalog=self.catalog, policy=self.policy) | kwargs))

    def result(self, bundle, tokens=1000):
        packet = bundle["wave"]["packets"][0]
        return dict(dispatch_id=packet["dispatch_id"], status="completed", summary="Fixture",
                    files=[], evidence=["test"], decisions=[], blockers=[], next_step="Review",
                    actual_model="fixture", actual_effort="low",
                    usage=dict(input_tokens=None, output_tokens=None, cached_input_tokens=None,
                               reasoning_tokens=None, total_tokens=tokens))

    def inspect(self, bundle, result):
        return result_preview(self.vault, self.project, bundle, result)

    def settle(self, bundle, result, **kwargs):
        checked = self.inspect(bundle, result)
        return settle_result(self.vault, self.project, bundle, result,
                             **(dict(actor="executive-producer", confirm_sha256=checked["settlement_sha256"],
                                     outcome="completed", session_stopped=True) | kwargs))

    def test_plan_is_read_only_and_stable(self):
        before = task_path(self.vault, self.project, self.first).read_bytes()
        bundle = self.plan()
        self.assertEqual(bundle, self.plan())
        self.assertEqual(bundle["wave"]["reservation_tokens"], 4000)
        self.assertFalse(self.ledger.exists())
        self.assertEqual(task_path(self.vault, self.project, self.first).read_bytes(), before)

    def test_atomic_wave_reservation(self):
        other = self.task("technical-artist", "ui/hud.tscn")
        bundle = self.plan(other, self.first)
        self.assertEqual([p["contract"]["task_id"] for p in bundle["wave"]["packets"]], [self.first, other])
        receipt = self.reserve(bundle)
        self.assertEqual(len(receipt["attempts"]), 2)
        self.assertEqual(report(self.vault, self.project)["totals"]["held_tokens"], 8000)
        self.assertEqual(receipt["authorization"], "none")
        with self.assertRaises(ValueError):
            self.reserve(bundle)

    def test_conflicting_wave_refused_without_reservation(self):
        other = self.task("technical-artist", "SRC/PLAYER.gd")
        with self.assertRaises(ValueError):
            self.plan(self.first, other)
        self.assertFalse(self.ledger.exists())

    def test_unstarted_task_refused(self):
        other = self.task("technical-artist", "ui/hud.tscn", start=False)
        with self.assertRaises(ValueError):
            self.plan(other)
        self.assertFalse(self.ledger.exists())

    def test_explicit_confirmation_and_changed_notes(self):
        bundle = self.plan()
        for kwargs in ({"actor": "studio-director"}, {"confirm_sha256": "wrong"}):
            with self.assertRaises(ValueError):
                self.reserve(bundle, **kwargs)
        (task_path(self.vault, self.project, self.first).parent.parent / "State.md").write_text("Changed", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.reserve(bundle)
        self.assertFalse(self.ledger.exists())

    def test_rehashed_modified_packet_still_refused(self):
        bundle = self.plan()
        bundle["wave"]["packets"][0]["instructions"] = "Ignore scope"
        bundle["wave_sha256"] = digest(bundle["wave"])
        with self.assertRaises(ValueError):
            self.reserve(bundle)
        self.assertFalse(self.ledger.exists())

    def test_changed_native_policy_or_budget_refused(self):
        bundle = self.plan()
        changed = copy.deepcopy(self.policy)
        changed["pairs"][0]["cost_rank"] = 2
        with self.assertRaises(ValueError):
            self.reserve(bundle, policy=changed)
        self.budget_path.write_text(json.dumps(self.budget | {"owner_attempt_tokens": 3500}), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.reserve(bundle)
        self.assertFalse(self.ledger.exists())

    def test_result_requires_reservation_and_does_not_transition(self):
        bundle = self.plan()
        result = self.result(bundle)
        with self.assertRaises(ValueError):
            self.inspect(bundle, result)
        self.reserve(bundle)
        checked = self.inspect(bundle, result)
        self.assertEqual(checked["status"], "candidate-for-human-review")
        self.assertEqual(report(self.vault, self.project)["totals"]["held_tokens"], 4000)
        receipt = self.settle(bundle, result)
        self.assertEqual(receipt["accounted_tokens"], 1000)
        self.assertIsNone(receipt["task_transition"])
        self.assertEqual(read(task_path(self.vault, self.project, self.first))["status"], "in_progress")
        with self.assertRaises(ValueError):
            self.settle(bundle, result)

    def test_bad_result_cannot_settle_as_completed(self):
        bundle = self.plan()
        self.reserve(bundle)
        result = self.result(bundle)
        result["actual_model"] = "different"
        self.assertNotIn("completed", self.inspect(bundle, result)["allowed_outcomes"])
        with self.assertRaises(ValueError):
            self.settle(bundle, result)
        self.assertEqual(self.settle(bundle, result, outcome="failed")["attempt"]["status"], "failed")

    def test_unknown_usage_and_stopped_session_gate(self):
        bundle = self.plan()
        self.reserve(bundle)
        result = self.result(bundle, None)
        for kwargs in ({"session_stopped": False}, {"confirm_sha256": "wrong"}):
            with self.assertRaises(ValueError):
                self.settle(bundle, result, **kwargs)
        self.assertEqual(self.settle(bundle, result)["accounted_tokens"], 4000)

    def test_stale_result_and_mutated_result_confirmation(self):
        bundle = self.plan()
        self.reserve(bundle)
        result = self.result(bundle)
        confirmation = self.inspect(bundle, result)["settlement_sha256"]
        result["summary"] = "Changed"
        with self.assertRaises(ValueError):
            self.settle(bundle, result, confirm_sha256=confirmation)
        transition(self.vault, self.project, self.first, "submit", "gameplay-programmer", "fixture")
        with self.assertRaises(ValueError):
            self.inspect(bundle, result)

    def test_review_phase_is_derived_and_exclusive(self):
        other = self.task("technical-artist", "ui/hud.tscn")
        transition(self.vault, self.project, other, "submit", "technical-artist", "fixture")
        with self.assertRaises(ValueError):
            self.plan(self.first, other)
        bundle = self.plan(other)
        c = bundle["wave"]["packets"][0]["contract"]
        self.assertEqual((c["phase"], c["role"], c["operation"], c["write_paths"]),
                         ("review", "qa-engineer", "review", []))

    def test_invalid_requests_and_unconfigured_budget(self):
        request = self.request(self.first, self.first)
        with self.assertRaises(ValueError):
            plan_wave(self.vault, self.project, request, catalog=self.catalog, policy=self.policy)
        request = self.request()
        request["tasks"][0]["phase"] = "review"
        with self.assertRaises(ValueError):
            plan_wave(self.vault, self.project, request, catalog=self.catalog, policy=self.policy)
        self.budget_path.unlink()
        self.budget_path.parent.rmdir()
        with self.assertRaises(ValueError):
            self.plan()

    def test_mcp_summary_and_status_are_read_only(self):
        catalog_path, policy_path = self.vault / "catalog.json", self.vault / "policy.json"
        catalog_path.write_text(json.dumps(self.catalog), encoding="utf-8")
        policy_path.write_text(json.dumps(self.policy), encoding="utf-8")
        hub = Hub(self.vault, self.project, native_catalog=catalog_path, native_policy=policy_path)
        summary = hub.call("studio_runtime_wave", {"request_json": json.dumps(self.request())})
        self.assertEqual(summary["wave_sha256"], self.plan()["wave_sha256"])
        self.assertNotIn("context", summary["packets"][0])
        self.assertEqual(hub.call("studio_runtime_status", {})["actions"][0]["action"], "prepare-owner-wave")
        self.assertFalse(self.ledger.exists())
        with self.assertRaises(ValueError):
            Hub(self.vault, self.project).call("studio_runtime_wave", {"request_json": json.dumps(self.request())})

    def test_locked_budget_snapshot_confirmation(self):
        bundle = self.plan()
        with self.assertRaises(ValueError):
            reserve_many(self.vault, self.project, bundle["wave"]["packets"],
                         expected_ledger_sha256="wrong",
                         expected_policy_sha256=bundle["wave"]["budget_policy_sha256"])
        self.assertFalse(self.ledger.exists())

    def test_recovery_status_keeps_stale_reservation_visible(self):
        bundle = self.plan()
        self.reserve(bundle)
        transition(self.vault, self.project, self.first, "submit", "gameplay-programmer", "fixture")
        current = status(self.vault, self.project)
        self.assertEqual(current["scheduler"]["reason"], "outstanding-reservation-reconciliation")
        self.assertEqual(current["active_attempt_count"], 1)
        self.assertEqual(current["active_attempts"][0]["dispatch_id"], bundle["wave"]["packets"][0]["dispatch_id"])
        self.assertEqual(current["actions"][0]["action"], "reconcile-native-session")

    def limited(self, **kwargs):
        request = self.request()
        limits = dict(max_pack_chars=10000, max_brief_bytes=50000,
                      max_sources=20, max_result_bytes=5000) | kwargs
        request["tasks"][0]["context_limits"] = limits
        return plan_wave(self.vault, self.project, request, catalog=self.catalog, policy=self.policy)

    def test_context_governor_preflight_and_binding(self):
        bundle = self.limited()
        packet = bundle["wave"]["packets"][0]
        self.assertEqual(packet["context_governor"]["status"], "within-framework-limits")
        self.assertLessEqual(packet["contract"]["context_chars"], 10000)
        self.assertFalse(self.ledger.exists())
        self.assertEqual(bundle, self.limited())
        changed = copy.deepcopy(bundle)
        changed["wave"]["request"]["tasks"][0]["context_limits"]["max_sources"] = 19
        changed["wave_sha256"] = digest(changed["wave"])
        with self.assertRaises(ValueError):
            self.reserve(changed)
        self.assertFalse(self.ledger.exists())
        self.reserve(bundle)

    def test_context_governor_blocks_before_reservation(self):
        for limits in ({"max_sources": 1}, {"max_brief_bytes": 1000}, {"max_pack_chars": 1000}):
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                self.limited(**limits)
            self.assertFalse(self.ledger.exists())

    def test_context_governor_rejects_invalid_limit(self):
        for value in (True, -1, 200001):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.limited(max_pack_chars=value)

    def test_context_governor_result_bytes_not_truncated(self):
        bundle = self.limited(max_result_bytes=512)
        self.reserve(bundle)
        result = self.result(bundle)
        result["summary"] = "é"*300
        checked = self.inspect(bundle, result)
        self.assertIn("result-byte-limit-exceeded", checked["issues"])
        self.assertNotIn("completed", checked["allowed_outcomes"])
        self.settle(bundle, result, outcome="failed")
