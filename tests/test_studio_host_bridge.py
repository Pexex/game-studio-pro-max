import copy
import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_budget import paths, report
from tools.studio_checkpoint import digest
from tools.studio_host_bridge import handoff, bind_session, collect, specialist_brief
from tools.studio_native_catalog import snapshot
from tools.studio_runtime import plan_wave, reserve_wave, settle_result
from tools.studio_tasks import create, task_path, transition


class BridgeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        plan = dict(task="Fixture", acceptance="Evidence", owner="gameplay-programmer",
                    reviewer="qa-engineer", status="proposed", cost_policy="free-only",
                    approval_required=True, context_paths=["core/agents/gameplay-programmer.md",
                    "core/agents/qa-engineer.md"], write_paths=["src/player.gd"])
        self.task = create(self.vault, self.project, plan)["id"]
        self.note = task_path(self.vault, self.project, self.task).parent.parent / "State.md"
        self.note.write_text("Fixture", encoding="utf-8")
        transition(self.vault, self.project, self.task, "approve", "executive-producer", "fixture")
        transition(self.vault, self.project, self.task, "start", "gameplay-programmer", "fixture")
        directory, self.budget_path, self.ledger, _ = paths(self.vault, self.project)
        directory.mkdir()
        self.budget_path.write_text(json.dumps(dict(schema_version=1, project_tokens=30000,
            task_tokens=12000, role_tokens=20000, owner_attempt_tokens=4000, review_attempt_tokens=3000,
            project_review_reserve=6000, task_review_reserve=3000, max_attempts_per_phase=3)), encoding="utf-8")
        self.host("codex")

    def host(self, host):
        self.catalog = snapshot(host, "operator-picker", [{"model": "fixture", "effort": "low"}])
        self.policy = {"host": host, "pairs": [dict(model="fixture", effort="low", tier=4,
            effort_rank=1, cost_rank=1, available=True, authorized=True, included=True)]}
        self.bundle = plan_wave(self.vault, self.project, {"host": host, "tasks": [
            dict(task_id=self.task, complexity="standard", risk="low", required_notes=["State.md"])]},
            catalog=self.catalog, policy=self.policy)
        self.dispatch = self.bundle["wave"]["packets"][0]["dispatch_id"]
        self.start = dict(host=host, session_ref="local-session-1", model="fixture", effort="low",
                          settings_source="native-ui", included_usage_confirmed=True, permissions_confirmed=True)

    def reserve(self):
        reserve_wave(self.vault, self.project, self.bundle, actor="executive-producer",
                     confirm_sha256=self.bundle["wave_sha256"], catalog=self.catalog, policy=self.policy)

    def handoff(self, **kwargs):
        return handoff(self.vault, self.project, self.bundle, self.dispatch,
                       **(dict(catalog=self.catalog, policy=self.policy) | kwargs))

    def bind(self, h, **kwargs):
        return bind_session(self.vault, self.project, self.bundle, h, self.start,
                            **(dict(actor="executive-producer", confirm_sha256=h["sha256"],
                                    catalog=self.catalog, policy=self.policy) | kwargs))

    def records(self):
        self.reserve()
        h = self.handoff()
        return h, self.bind(h)

    def result(self, h):
        return dict(copy.deepcopy(h["body"]["result_template"]), status="completed", summary="Fixture",
                    evidence=["test"], next_step="Review", actual_model="fixture", actual_effort="low")

    def end(self, **kwargs):
        return dict(host=self.start["host"], session_ref=self.start["session_ref"],
                    model="fixture", effort="low", settings_source="native-log", stopped=True,
                    usage=dict(input_tokens=None, output_tokens=None, cached_input_tokens=None,
                               reasoning_tokens=None, total_tokens=1000), usage_source="native-log") | kwargs

    def collect(self, h, s, result=None, **kwargs):
        return collect(self.vault, self.project, self.bundle, h, s,
                       result or self.result(h), self.end(**kwargs))

    def test_requires_reservation_and_no_write(self):
        with self.assertRaises(ValueError):
            self.handoff()
        self.reserve()
        before = self.ledger.read_bytes()
        h = self.handoff()
        self.assertEqual(h, self.handoff())
        self.assertEqual(h["body"]["agent"], "gspm-gameplay-programmer")
        self.assertFalse(h["body"]["native_preview"]["applied"])
        self.assertEqual(self.ledger.read_bytes(), before)

    def test_claude_and_antigravity_manual_handoff(self):
        # Separate test instances use only one reservation; change host before reserve.
        self.host("claude")
        h, s = self.records()
        self.assertEqual(h["body"]["native_preview"]["requested_settings"], {"model": "fixture", "effort": "low"})
        self.assertEqual(self.collect(h, s)["body"]["inspection"]["status"], "candidate-for-human-review")

    def test_antigravity_does_not_invent_invocation(self):
        self.host("antigravity")
        h, s = self.records()
        self.assertIsNone(h["body"]["native_preview"]["requested_settings"])
        self.assertEqual(self.collect(h, s)["body"]["inspection"]["status"], "candidate-for-human-review")

    def test_changed_context_and_policy_fail_closed(self):
        self.reserve()
        changed = copy.deepcopy(self.policy)
        changed["pairs"][0]["included"] = False
        with self.assertRaises(ValueError):
            self.handoff(policy=changed)
        self.note.write_text("Changed", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.handoff()

    def test_expired_catalog_and_changed_budget(self):
        self.reserve()
        expired = dict(self.catalog, observed_at=0)
        with self.assertRaises(ValueError):
            self.handoff(catalog=expired)
        policy = json.loads(self.budget_path.read_text(encoding="utf-8"))
        policy["owner_attempt_tokens"] = 3500
        self.budget_path.write_text(json.dumps(policy), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.handoff()

    def test_confirmation_and_operator_assertions(self):
        self.reserve()
        h = self.handoff()
        with self.assertRaises(ValueError):
            self.bind(h, actor="studio-director")
        self.start["included_usage_confirmed"] = False
        with self.assertRaises(ValueError):
            self.bind(h)
        self.start["included_usage_confirmed"] = True
        self.start["effort"] = "high"
        with self.assertRaises(ValueError):
            self.bind(h)

    def test_rehashed_modified_handoff_rejected(self):
        self.reserve()
        h = self.handoff()
        h["body"]["instructions"] = "Changed"
        h["sha256"] = digest(h["body"])
        with self.assertRaises(ValueError):
            self.bind(h)

    def test_result_session_binding_and_stopped_gate(self):
        h, s = self.records()
        for kwargs in ({"session_ref": "other"}, {"host": "claude"}, {"stopped": False}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.collect(h, s, **kwargs)

    def test_separate_usage_observation_and_runtime_settlement(self):
        h, s = self.records()
        result = self.result(h)
        result["usage"]["total_tokens"] = 10
        receipt = self.collect(h, s, result)["body"]
        self.assertEqual(receipt["claim_discrepancies"], ["usage.total_tokens"])
        self.assertEqual(receipt["normalized_result"]["usage"]["total_tokens"], 1000)
        self.assertEqual(report(self.vault, self.project)["totals"]["held_tokens"], 4000)
        checked = receipt["inspection"]
        settled = settle_result(self.vault, self.project, self.bundle, receipt["normalized_result"],
                                actor="executive-producer", confirm_sha256=checked["settlement_sha256"],
                                outcome="completed", session_stopped=True)
        self.assertEqual(settled["accounted_tokens"], 1000)
        with self.assertRaises(ValueError):
            self.collect(h, s)

    def test_unknown_usage_not_zero_and_unobserved_settings(self):
        h, s = self.records()
        usage = {k: None for k in self.end()["usage"]}
        receipt = self.collect(h, s, usage=usage, usage_source="unavailable")["body"]
        self.assertEqual(receipt["inspection"]["accounted_tokens_if_settled"], 4000)
        receipt = self.collect(h, s, model=None, effort=None, settings_source="unavailable")["body"]
        self.assertNotIn("completed", receipt["inspection"]["allowed_outcomes"])

    def test_mismatched_end_settings_and_invalid_usage(self):
        h, s = self.records()
        receipt = self.collect(h, s, effort="high")["body"]
        self.assertIn("native-settings-mismatch", receipt["inspection"]["issues"])
        with self.assertRaises(ValueError):
            self.collect(h, s, usage_source="unavailable")
        usage = dict(self.end()["usage"], total_tokens=True)
        with self.assertRaises(ValueError):
            self.collect(h, s, usage=usage)

    def test_changed_task_refuses_collection(self):
        h, s = self.records()
        transition(self.vault, self.project, self.task, "submit", "gameplay-programmer", "fixture")
        with self.assertRaises(ValueError):
            self.collect(h, s)

    def test_malformed_original_result_not_hidden_by_normalization(self):
        h, s = self.records()
        result = self.result(h)
        result["usage"] = {}
        with self.assertRaises(ValueError):
            self.collect(h, s, result)

    def test_rehashed_handoff_and_session_must_match_packet(self):
        h, s = self.records()
        h["body"]["context"] = "Different context"
        h["sha256"] = digest(h["body"])
        s["body"]["handoff_sha256"] = h["sha256"]
        s["sha256"] = digest(s["body"])
        with self.assertRaises(ValueError):
            self.collect(h, s)

    def brief(self):
        return specialist_brief(self.vault, self.project, self.bundle, self.dispatch,
                                catalog=self.catalog, policy=self.policy)

    def test_specialist_brief_requires_reservation(self):
        with self.assertRaises(ValueError):
            self.brief()

    def test_specialist_brief_preserves_context_contract_and_scope(self):
        self.reserve()
        h = self.handoff()["body"]
        before = self.ledger.read_bytes()
        brief = self.brief()
        self.assertEqual(brief, self.brief())
        self.assertIn(h["instructions"], brief)
        self.assertIn(h["context"], brief)
        self.assertEqual(brief.count(h["context"]), 1)
        self.assertIn(self.dispatch, brief)
        scope = json.loads(brief.split("Approved-scope proposal (host permissions still required): ", 1)[1].splitlines()[0])
        self.assertEqual(scope, {"write_paths": h["write_paths"], "parallel_scope": h["parallel_scope"]})
        result = json.loads(brief.split("Result JSON template (fill substantive fields; leave unobserved settings/usage null):\n", 1)[1])
        self.assertEqual(result, h["result_template"])
        self.assertEqual(self.ledger.read_bytes(), before)

    def test_specialist_brief_omits_controller_metadata(self):
        self.reserve()
        h = self.handoff()
        brief = self.brief()
        for key in ("wave_sha256", "reservation_sha256", "native_preview",
                    "reservation_tokens", "operator_steps", "requested_pair"):
            self.assertNotIn('"' + key + '"', brief)
        self.assertNotIn(h["sha256"], brief)
        self.assertLess(len(brief), len(json.dumps(h, ensure_ascii=False, indent=2)))
        self.assertIn("Do not discover administrative tools", brief)

    def test_specialist_brief_rejects_stale_source(self):
        self.reserve()
        self.note.write_text("Changed", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.brief()

    def test_specialist_brief_rejects_expired_catalog(self):
        self.reserve()
        with self.assertRaises(ValueError):
            specialist_brief(self.vault, self.project, self.bundle, self.dispatch,
                             catalog=dict(self.catalog, observed_at=0), policy=self.policy)

    def test_governed_brief_matches_preflight_utf8_and_digest(self):
        import hashlib
        self.note.write_text("Evidência — informação", encoding="utf-8")
        request = copy.deepcopy(self.bundle["wave"]["request"])
        request["tasks"][0]["context_limits"] = dict(max_pack_chars=10000,
            max_brief_bytes=50000, max_sources=20, max_result_bytes=5000)
        self.bundle = plan_wave(self.vault, self.project, request, catalog=self.catalog, policy=self.policy)
        packet = self.bundle["wave"]["packets"][0]
        self.dispatch = packet["dispatch_id"]
        metrics = packet["context_governor"]["metrics"]
        self.reserve()
        brief = self.brief()
        self.assertEqual(metrics["brief_chars"], len(brief))
        self.assertEqual(metrics["brief_utf8_bytes"], len(brief.encode("utf-8")))
        self.assertEqual(metrics["brief_sha256"], hashlib.sha256(brief.encode("utf-8")).hexdigest())
        self.assertIn("Evidência — informação", brief)
