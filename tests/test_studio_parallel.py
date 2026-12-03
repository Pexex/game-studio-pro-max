import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_tasks import create, transition, task_path, read
from tools.studio_checkpoint import digest
from tools.studio_budget import paths, preview as budget_preview, binding, reserve, reserve_many, settle, report
from tools.studio_parallel import preview, scope, contract_scope
from tools.studio_mcp import Hub


class ParallelTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        self.first = self.task("gameplay-programmer", ["src/inventory.gd"], ["src/types.gd"])
        directory, self.policy_path, self.ledger, self.lock = paths(self.vault, self.project)
        directory.mkdir()
        self.policy = dict(schema_version=1, project_tokens=30000, task_tokens=12000,
                           role_tokens=20000, owner_attempt_tokens=4000, review_attempt_tokens=3000,
                           project_review_reserve=6000, task_review_reserve=3000, max_attempts_per_phase=3)
        self.policy_path.write_text(json.dumps(self.policy), encoding="utf-8")

    def task(self, role, writes, reads, *, start=True, parallel=True, priority=50, dependencies=()):
        plan = dict(task="Fixture", acceptance="Evidence", owner=role, reviewer="qa-engineer",
                    status="proposed", cost_policy="free-only", approval_required=True,
                    parallel_safe=parallel, read_paths=reads, write_paths=writes,
                    priority=priority, depends_on=list(dependencies))
        task = create(self.vault, self.project, plan)["id"]
        transition(self.vault, self.project, task, "approve", "executive-producer", "fixture")
        if start:
            transition(self.vault, self.project, task, "start", role, "fixture")
        return task

    def packet(self, task_id, phase="owner", host="codex"):
        task = read(task_path(self.vault, self.project, task_id))
        role = task["plan"]["owner" if phase == "owner" else "reviewer"]
        budget = budget_preview(self.vault, self.project, task, phase, role)
        context = {"manifest": [], "context": "fixture"}
        contract = dict(project=self.project, task_id=task_id, task_sha256=digest(task),
                        phase=phase, role=role, model="fixture", effort="low", host=host,
                        context_sha256=digest(context), budget=binding(budget),
                        parallel_scope=contract_scope(task["plan"], phase),
                        write_paths=task["plan"]["write_paths"] if phase == "owner" else [])
        return dict(status="awaiting-native-confirmation", authorization="none",
                    dispatch_id="DSP-" + digest(contract), contract=contract, context=context)

    def test_independent_tasks_share_read_only_dependency(self):
        second = self.task("technical-artist", ["ui/hud.tscn"], ["src/types.gd"])
        wave = preview(self.vault, self.project)
        self.assertEqual({x["task_id"] for x in wave["candidates"]}, {self.first, second})
        self.assertEqual(wave["proposed_reservation_tokens"], 8000)
        self.assertFalse(self.ledger.exists())
        result = reserve_many(self.vault, self.project, [self.packet(self.first), self.packet(second)])
        self.assertEqual(len(result["attempts"]), 2)
        self.assertEqual(report(self.vault, self.project)["totals"]["held_tokens"], 8000)

    def test_casefold_and_read_write_conflict_is_atomic(self):
        second = self.task("technical-artist", ["ui/hud.tscn"], ["SRC/Inventory.gd"])
        with self.assertRaises(ValueError):
            reserve_many(self.vault, self.project, [self.packet(self.first), self.packet(second)])
        self.assertFalse(self.ledger.exists())
        self.assertEqual(len(preview(self.vault, self.project)["candidates"]), 1)

    def test_parent_path_overlap(self):
        second = self.task("software-architect", ["src"], [])
        with self.assertRaises(ValueError):
            reserve_many(self.vault, self.project, [self.packet(self.first), self.packet(second)])

    def test_single_reserve_cannot_bypass_conflict(self):
        second = self.task("technical-artist", ["src/inventory.gd"], [])
        packet = self.packet(self.first)
        reserve(self.vault, self.project, packet)
        before = self.ledger.read_bytes()
        with self.assertRaises(ValueError):
            reserve(self.vault, self.project, self.packet(second))
        self.assertEqual(self.ledger.read_bytes(), before)
        settle(self.vault, self.project, packet["dispatch_id"], "abandoned")
        reserve(self.vault, self.project, self.packet(second))
        self.assertEqual(report(self.vault, self.project)["totals"]["held_tokens"], 8000)

    def test_undeclared_scope_is_exclusive(self):
        second = self.task("technical-artist", [], [], parallel=False)
        with self.assertRaises(ValueError):
            reserve_many(self.vault, self.project, [self.packet(self.first), self.packet(second)])
        reserve(self.vault, self.project, self.packet(second))

    def test_same_role_is_serialized(self):
        second = self.task("gameplay-programmer", ["src/other.gd"], [])
        with self.assertRaises(ValueError):
            reserve_many(self.vault, self.project, [self.packet(self.first), self.packet(second)])

    def test_budget_aggregate_and_review_reserve(self):
        second = self.task("technical-artist", ["ui/hud.tscn"], [])
        self.policy_path.write_text(json.dumps(self.policy | {"project_tokens": 10000, "project_review_reserve": 3000}), encoding="utf-8")
        self.assertEqual(len(preview(self.vault, self.project)["candidates"]), 1)
        with self.assertRaises(ValueError):
            reserve_many(self.vault, self.project, [self.packet(self.first), self.packet(second)])
        self.assertFalse(self.ledger.exists())

    def test_dependencies_and_explicit_start(self):
        second = self.task("technical-artist", ["ui/hud.tscn"], [], start=False, dependencies=[self.first])
        row = next(x for x in preview(self.vault, self.project)["deferred"] if x["task_id"] == second)
        self.assertIn("unfinished-dependency", row["reasons"])
        self.assertIn("requires-explicit-start", row["reasons"])

    def test_review_priority_and_exclusivity(self):
        second = self.task("technical-artist", ["ui/hud.tscn"], [])
        transition(self.vault, self.project, second, "submit", "technical-artist", "fixture")
        wave = preview(self.vault, self.project)
        self.assertEqual([x["task_id"] for x in wave["candidates"]], [second])
        with self.assertRaises(ValueError):
            reserve_many(self.vault, self.project, [self.packet(self.first), self.packet(second, "review")])

    def test_stale_outstanding_attempt_requires_reconciliation(self):
        second = self.task("technical-artist", ["ui/hud.tscn"], [])
        packet = self.packet(self.first)
        reserve(self.vault, self.project, packet)
        transition(self.vault, self.project, self.first, "submit", "gameplay-programmer", "fixture")
        with self.assertRaises(ValueError):
            preview(self.vault, self.project)
        with self.assertRaises(ValueError):
            reserve(self.vault, self.project, self.packet(second))
        settle(self.vault, self.project, packet["dispatch_id"], "completed", 1000)
        self.assertEqual(preview(self.vault, self.project)["active_count"], 0)

    def test_mixed_hosts_and_stale_packet_reject_whole_batch(self):
        second = self.task("technical-artist", ["ui/hud.tscn"], [])
        with self.assertRaises(ValueError):
            reserve_many(self.vault, self.project, [self.packet(self.first), self.packet(second, host="claude")])
        stale = self.packet(second)
        transition(self.vault, self.project, second, "submit", "technical-artist", "fixture")
        with self.assertRaises(ValueError):
            reserve_many(self.vault, self.project, [self.packet(self.first), stale])
        self.assertFalse(self.ledger.exists())

    def test_scope_validation_and_mcp_preview(self):
        for plan in ({"parallel_safe": True}, {"parallel_safe": "yes"},
                     {"parallel_safe": True, "read_paths": ["../secret"], "write_paths": []},
                     {"parallel_safe": True, "read_paths": ["src/A", "src/a"], "write_paths": []}):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                scope(plan)
        hub = Hub(self.vault, self.project)
        self.assertEqual(hub.call("studio_parallel", {"limit": 1})["candidates"][0]["task_id"], self.first)
        self.assertFalse(self.ledger.exists())

    def test_capacity_and_no_policy(self):
        for role in ("technical-artist", "software-architect", "audio-implementer", "animation-designer"):
            self.task(role, [role + ".txt"], [])
        wave = preview(self.vault, self.project)
        self.assertEqual(len(wave["candidates"]), 4)
        self.assertEqual(wave["deferred_count"], 1)
        self.policy_path.unlink()
        self.policy_path.parent.rmdir()
        self.assertEqual(preview(self.vault, self.project)["candidates"], [])
