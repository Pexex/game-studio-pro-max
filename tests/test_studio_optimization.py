import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_tasks import create, transition, task_path
from tools.studio_budget import paths, reserve, settle
from tools.studio_dispatch import prepare
from tools.studio_native_catalog import snapshot
from tools.studio_optimization import record, report, registry
from tools.studio_mcp import Hub


class OptimizationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        self.plan = dict(task="Fixture", acceptance="Same acceptance", owner="gameplay-programmer",
                         reviewer="qa-engineer", status="proposed", cost_policy="free-only",
                         approval_required=True, evaluation_group="inventory",
                         context_paths=["core/agents/gameplay-programmer.md", "core/agents/qa-engineer.md"])
        self.task = self.new_task()
        directory, policy, _, _ = paths(self.vault, self.project)
        directory.mkdir()
        policy.write_text(json.dumps(dict(schema_version=1, project_tokens=1000000,
            task_tokens=20000, role_tokens=1000000, owner_attempt_tokens=5000,
            review_attempt_tokens=3000, project_review_reserve=10000,
            task_review_reserve=3000, max_attempts_per_phase=3)), encoding="utf-8")

    def new_task(self):
        task = create(self.vault, self.project, self.plan)["id"]
        root = task_path(self.vault, self.project, task).parent.parent
        (root / "State.md").write_text("Fixture state", encoding="utf-8")
        self.step(task, "approve", "executive-producer")
        self.step(task, "start", "gameplay-programmer")
        return task

    def step(self, task, action, actor):
        transition(self.vault, self.project, task, action, actor, "fixture")

    def attempt(self, task, phase, model, tokens, outcome="completed", result_present=True):
        catalog = snapshot("codex", "operator-picker", [{"model": model, "effort": "low"}])
        policy = {"host": "codex", "pairs": [dict(model=model, effort="low", tier=4,
            effort_rank=1, cost_rank=1, available=True, authorized=True, included=True)]}
        packet = prepare(self.vault, self.project, task, "codex", "standard", "low", ["State.md"],
                         phase=phase, catalog=catalog, policy=policy)
        reserve(self.vault, self.project, packet)
        settle(self.vault, self.project, packet["dispatch_id"], outcome, tokens)
        result = dict(dispatch_id=packet["dispatch_id"], status="completed" if outcome == "completed" else "blocked",
                      summary="Fixture", files=[], evidence=["fixture test"], decisions=[], blockers=[],
                      next_step="Review", actual_model=model, actual_effort="low",
                      usage=dict(input_tokens=None, output_tokens=None, cached_input_tokens=None,
                                 reasoning_tokens=None, total_tokens=tokens))
        return {"packet": packet, "result": result if result_present else None}

    def finish(self, task, model="small", tokens=1000, *, retry=False, missing=False):
        entries = []
        if retry:
            entries.append(self.attempt(task, "owner", model, 500, "failed"))
        entries.append(self.attempt(task, "owner", model, tokens, result_present=not missing))
        self.step(task, "submit", "gameplay-programmer")
        entries.append(self.attempt(task, "review", "reviewer", 500))
        self.step(task, "accept", "qa-engineer")
        self.step(task, "close", "executive-producer")
        return entries

    def record(self, task, entries, **kwargs):
        return record(self.vault, self.project, task, entries,
                      **(dict(actor="executive-producer", quality=4, note="Reviewed fixture",
                              evidence=["fixture test"]) | kwargs))

    def test_reviewed_task_and_total_cost(self):
        entries = self.finish(self.task)
        row = self.record(self.task, entries)
        self.assertTrue(row["eligible"])
        self.assertEqual(row["reported_tokens"], 1500)
        result = report(self.vault, self.project, "inventory")
        self.assertEqual(result["comparisons"][0]["variants"][0]["median_total_tokens"], 1500)
        self.assertEqual(result["pilot_candidates"], [])
        with self.assertRaises(ValueError):
            self.record(self.task, entries)

    def test_unknown_usage_not_zero(self):
        row = self.record(self.task, self.finish(self.task, tokens=None))
        self.assertFalse(row["eligible"])
        self.assertIn("unknown-usage", row["exclusions"])
        self.assertEqual(row["accounted_tokens"], 5500)

    def test_missing_result_and_low_quality_excluded(self):
        row = self.record(self.task, self.finish(self.task, missing=True), quality=3)
        self.assertIn("missing-result", row["exclusions"])
        self.assertIn("quality-below-threshold", row["exclusions"])

    def test_retry_cost_retained(self):
        row = self.record(self.task, self.finish(self.task, retry=True))
        self.assertEqual(row["reported_tokens"], 2000)
        self.assertEqual(row["failed_attempts"], 1)
        self.assertIn("mixed-phase-configuration", row["exclusions"])

    def test_complete_bundle_and_ledger_usage(self):
        entries = self.finish(self.task)
        with self.assertRaises(ValueError):
            self.record(self.task, entries[:1])
        entries[0]["result"]["usage"]["total_tokens"] = 1
        with self.assertRaises(ValueError):
            self.record(self.task, entries)
        self.assertFalse(registry(self.vault, self.project).exists())

    def test_producer_gate_and_no_open_task_evaluation(self):
        with self.assertRaises(ValueError):
            self.record(self.task, [])
        entries = self.finish(self.task)
        with self.assertRaises(ValueError):
            self.record(self.task, entries, actor="gameplay-programmer")

    def test_unobserved_settings_excluded(self):
        entries = self.finish(self.task)
        entries[0]["result"]["actual_model"] = None
        row = self.record(self.task, entries)
        self.assertIn("unobserved-or-mismatched-settings", row["exclusions"])

    def test_comparable_samples_propose_pilot_only(self):
        for i in range(10):
            task = self.task if i == 0 else self.new_task()
            model, tokens = ("small", 1000) if i < 5 else ("large", 3000)
            self.record(task, self.finish(task, model, tokens))
        result = report(self.vault, self.project, "inventory")
        self.assertEqual(result["coverage"]["evaluated_tasks"], 10)
        self.assertEqual(result["pilot_candidate_count"], 1)
        self.assertEqual(result["pilot_candidates"][0]["candidate"], ["small", "low"])
        self.assertFalse(result["policy_changed"])
        self.assertEqual(result["authorization"], "none")
        pending = self.new_task()
        self.attempt(pending, "owner", "small", 1000)
        self.assertEqual(report(self.vault, self.project, "inventory")["pilot_candidates"], [])

    def test_different_acceptance_not_comparable(self):
        self.record(self.task, self.finish(self.task))
        self.plan["acceptance"] = "Different acceptance"
        other = self.new_task()
        self.record(other, self.finish(other, "large"))
        self.assertEqual(report(self.vault, self.project, "inventory")["cohort_count"], 2)

    def test_mcp_read_only_and_invalid_group(self):
        hub = Hub(self.vault, self.project)
        self.assertEqual(hub.call("studio_optimization", {"group": "inventory"})["cohort_count"], 0)
        self.assertFalse(registry(self.vault, self.project).exists())
        with self.assertRaises(ValueError):
            self.plan["evaluation_group"] = "../secret"
            self.new_task()

    def test_tampered_historical_packet_refused(self):
        entries = self.finish(self.task)
        entries[0]["packet"]["context"]["context"] += "tampered"
        with self.assertRaises(ValueError):
            self.record(self.task, entries)

    def test_started_untracked_task_and_changed_ledger_visible(self):
        self.record(self.task, self.finish(self.task))
        self.new_task()
        result = report(self.vault, self.project, "inventory")
        self.assertEqual(result["coverage"]["unreviewed_or_unrecorded"], 1)
        _, _, ledger, _ = paths(self.vault, self.project)
        data = json.loads(ledger.read_text(encoding="utf-8"))
        data["attempts"][0]["total_tokens"] += 1
        ledger.write_text(json.dumps(data), encoding="utf-8")
        result = report(self.vault, self.project, "inventory")
        self.assertEqual(result["coverage"]["stale_observations"], 1)
        self.assertEqual(result["comparisons"], [])
