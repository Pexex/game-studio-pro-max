import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_budget import report, reserve, settle, preview, validate_policy, paths
from tools.studio_dispatch import prepare
from tools.studio_tasks import create, transition, read, task_path
from tools.studio_native_catalog import snapshot
from tools.studio_mcp import Hub


class BudgetTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        self.plan = dict(task="Implement fixture", acceptance="Evidence", owner="gameplay-programmer",
                         reviewer="qa-engineer", status="proposed", cost_policy="free-only",
                         approval_required=True, context_paths=["core/agents/gameplay-programmer.md",
                         "core/agents/qa-engineer.md", ".agents/skills/game-feel/SKILL.md"])
        self.task = self.new_task()
        self.directory, self.policy_path, self.ledger, self.lock = paths(self.vault, self.project)
        self.policy = dict(schema_version=1, project_tokens=30000, task_tokens=12000,
                           role_tokens=20000, owner_attempt_tokens=4000, review_attempt_tokens=3000,
                           project_review_reserve=6000, task_review_reserve=3000, max_attempts_per_phase=3)
        self.directory.mkdir()
        self.write_policy()
        pair = dict(model="fixture", effort="low", tier=4, effort_rank=1, cost_rank=1,
                    available=True, authorized=True, included=True)
        self.catalog = snapshot("codex", "operator-picker", [{"model": "fixture", "effort": "low"}])
        self.native_policy = {"host": "codex", "pairs": [pair]}

    def new_task(self):
        task = create(self.vault, self.project, self.plan)["id"]
        path = task_path(self.vault, self.project, task)
        (path.parent.parent / "State.md").write_text("Fixture state", encoding="utf-8")
        transition(self.vault, self.project, task, "approve", "executive-producer", "fixture")
        transition(self.vault, self.project, task, "start", "gameplay-programmer", "fixture")
        return task

    def write_policy(self, **kwargs):
        self.policy_path.write_text(json.dumps(self.policy | kwargs), encoding="utf-8")

    def packet(self, task=None, **kwargs):
        args = dict(host="codex", complexity="standard", risk="low", required_notes=["State.md"],
                    catalog=self.catalog, policy=self.native_policy)
        return prepare(self.vault, self.project, task or self.task, **(args | kwargs))

    def reserve(self, packet=None):
        return reserve(self.vault, self.project, packet or self.packet())

    def settle(self, packet, outcome="completed", tokens=None):
        return settle(self.vault, self.project, packet["dispatch_id"], outcome, tokens)

    def test_preview_is_read_only_and_reserve_once(self):
        packet = self.packet()
        self.assertEqual(packet["contract"]["budget"]["reservation_tokens"], 4000)
        self.assertFalse(self.ledger.exists())
        self.reserve(packet)
        self.assertEqual(report(self.vault, self.project)["totals"]["held_tokens"], 4000)
        self.assertEqual(self.packet()["reason"], "token-governor")
        with self.assertRaises(ValueError):
            self.reserve(packet)

    def test_settlement_releases_unused_and_counts_actual_once(self):
        packet = self.packet()
        self.reserve(packet)
        self.settle(packet, tokens=1000)
        result = report(self.vault, self.project)["totals"]
        self.assertEqual((result["accounted_tokens"], result["reported_tokens"], result["held_tokens"]), (1000, 1000, 0))
        with self.assertRaises(ValueError):
            self.settle(packet, tokens=1000)
        self.assertEqual(self.packet()["contract"]["budget"]["attempt_number"], 2)

    def test_unknown_usage_holds_full_allowance(self):
        packet = self.packet()
        self.reserve(packet)
        self.settle(packet, "abandoned")
        result = report(self.vault, self.project)["totals"]
        self.assertEqual(result["accounted_tokens"], 4000)
        self.assertEqual(result["unknown_settled_attempts"], 1)
        self.assertEqual(self.packet()["contract"]["budget"]["prior_failures"], 1)

    def test_overrun_is_counted_not_clamped(self):
        packet = self.packet()
        self.reserve(packet)
        self.assertTrue(self.settle(packet, tokens=10000)["over_reservation"])
        self.assertEqual(report(self.vault, self.project)["totals"]["accounted_tokens"], 10000)
        self.assertIn("task-budget", self.packet()["budget"]["reasons"])

    def test_review_reserve_and_separate_phase(self):
        packet = self.packet()
        self.reserve(packet)
        self.settle(packet, tokens=8000)
        self.assertIn("task-budget", self.packet()["budget"]["reasons"])
        transition(self.vault, self.project, self.task, "submit", "gameplay-programmer", "fixture")
        review = self.packet(phase="review")
        self.assertEqual(review["contract"]["budget"]["reservation_tokens"], 3000)
        self.reserve(review)
        self.assertEqual(report(self.vault, self.project)["totals"]["accounted_tokens"], 11000)

    def test_project_and_role_budget_across_tasks(self):
        self.write_policy(project_tokens=10000, project_review_reserve=3000, role_tokens=6000)
        packet = self.packet()
        self.reserve(packet)
        self.settle(packet, tokens=4000)
        other = self.packet(self.new_task())
        self.assertIn("project-budget", other["budget"]["reasons"])
        self.assertIn("role-budget", other["budget"]["reasons"])

    def test_attempt_limit_and_failure_escalation(self):
        self.write_policy(max_attempts_per_phase=1)
        packet = self.packet()
        self.reserve(packet)
        self.settle(packet, "failed", 1)
        self.assertIn("attempt-limit", self.packet()["budget"]["reasons"])
        self.write_policy(max_attempts_per_phase=3)
        retry = self.packet()
        self.assertEqual(retry["contract"]["profile"], "T3")
        self.reserve(retry)
        self.settle(retry, "failed", 1)
        self.assertEqual(self.packet()["reason"], "stop-and-escalate")

    def test_stale_policy_and_task_refused(self):
        packet = self.packet()
        self.write_policy(owner_attempt_tokens=3500)
        with self.assertRaises(ValueError):
            self.reserve(packet)
        packet = self.packet()
        transition(self.vault, self.project, self.task, "submit", "gameplay-programmer", "fixture")
        with self.assertRaises(ValueError):
            self.reserve(packet)

    def test_lock_and_missing_policy_fail_closed(self):
        packet = self.packet()
        self.lock.touch()
        with self.assertRaises(FileExistsError):
            self.reserve(packet)
        self.lock.unlink()
        self.policy_path.unlink()
        with self.assertRaises(ValueError):
            self.packet()

    def test_legacy_unconfigured_and_mcp_read_only(self):
        hub = Hub(self.vault, self.project)
        self.assertTrue(hub.call("studio_budget", {})["enabled"])
        self.assertFalse(self.ledger.exists())
        self.policy_path.unlink()
        self.directory.rmdir()
        self.assertFalse(self.packet()["budget"]["enabled"])
        self.assertFalse(hub.call("studio_budget", {"task_id": self.task})["enabled"])

    def test_invalid_policy_and_corrupt_ledger(self):
        for kwargs in ({"role_tokens": True}, {"max_attempts_per_phase": 4},
                       {"project_review_reserve": 30000}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                validate_policy(self.policy | kwargs)
        self.ledger.write_text("{}", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.packet()

    def test_tampered_packet_and_negative_usage(self):
        packet = self.packet()
        packet["context"]["context"] += "changed"
        with self.assertRaises(ValueError):
            self.reserve(packet)
        packet = self.packet()
        self.reserve(packet)
        with self.assertRaises(ValueError):
            self.settle(packet, tokens=-1)
        self.assertEqual(report(self.vault, self.project)["totals"]["pending_attempts"], 1)

    def test_native_packet_binds_parallel_scope(self):
        self.plan.update(parallel_safe=True, read_paths=["src/types.gd"], write_paths=["src/inventory.gd"])
        task = self.new_task()
        packet = self.packet(task)
        self.assertEqual(packet["contract"]["parallel_scope"],
                         {"read_paths": ["src/types.gd"], "write_paths": ["src/inventory.gd"]})
        self.assertEqual(packet["contract"]["write_paths"], ["src/inventory.gd"])
        self.assertIn("undeclared dependencies", packet["instructions"])
        self.reserve(packet)
