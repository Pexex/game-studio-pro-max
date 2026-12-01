import tempfile
import unittest
from pathlib import Path
from tools.studio_tasks import create, queue, transition, task_path, read, write


class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.vault = Path(self.temp.name)
        self.plan = {"task": "Demo", "acceptance": "Evidence", "owner": "gameplay-programmer",
                     "reviewer": None, "status": "proposed", "cost_policy": "free-only",
                     "approval_required": True}

    def new(self, **kw):
        return create(self.vault, "demo", {**self.plan, **kw})["id"]

    def move(self, task, action, actor="executive-producer"):
        return transition(self.vault, "demo", task, action, actor, "Evidence")

    def rows(self):
        return queue(self.vault, "demo")

    def test_priority_and_approval(self):
        low = self.new(priority=10)
        high = self.new(priority=90)
        self.move(low, "approve")
        self.assertEqual([r["id"] for r in self.rows()], [high, low])
        self.assertEqual([r["id"] for r in self.rows() if r["ready"]], [low])

    def test_dependency_enforced_by_lifecycle(self):
        parent = self.new()
        child = self.new(depends_on=[parent])
        self.move(child, "approve")
        with self.assertRaises(ValueError):
            self.move(child, "start", "gameplay-programmer")
        self.move(parent, "approve")
        self.move(parent, "start", "gameplay-programmer")
        self.move(parent, "submit", "gameplay-programmer")
        self.move(parent, "close")
        self.assertTrue(next(r for r in self.rows() if r["id"] == child)["ready"])
        self.assertEqual(self.move(child, "start", "gameplay-programmer")["status"], "in_progress")

    def test_multiple_dependencies(self):
        a, b = self.new(), self.new()
        child = self.new(depends_on=[a, b])
        self.move(child, "approve")
        self.assertEqual(len(next(r for r in self.rows() if r["id"] == child)["blockers"]), 2)

    def test_cancel_blocks_child(self):
        a = self.new()
        b = self.new(depends_on=[a])
        with self.assertRaises(ValueError):
            self.move(a, "cancel", "gameplay-programmer")
        self.move(a, "cancel")
        self.move(b, "approve")
        self.assertEqual(next(r for r in self.rows() if r["id"] == b)["blockers"][0]["status"], "cancelled")
        with self.assertRaises(ValueError):
            self.new(depends_on=[a])

    def test_invalid_scheduling(self):
        a = self.new()
        for kw in ({"priority": -1}, {"priority": 101}, {"priority": True},
                   {"depends_on": [a, a]}, {"depends_on": "../x"}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                self.new(**kw)
        with self.assertRaises(FileNotFoundError):
            self.new(depends_on=["TASK-" + "0" * 32])

    def test_missing_dependency_fails_closed(self):
        a = self.new()
        b = self.new(depends_on=[a])
        self.move(b, "approve")
        task_path(self.vault, "demo", a).unlink()
        self.assertEqual(next(r for r in self.rows() if r["id"] == b)["blockers"][0]["status"], "missing")
        with self.assertRaises(ValueError):
            self.move(b, "start", "gameplay-programmer")

    def test_legacy_records(self):
        a = self.new()
        path = task_path(self.vault, "demo", a)
        record = read(path)
        del record["plan"]["priority"]
        del record["plan"]["depends_on"]
        write(path, record)
        self.move(a, "approve")
        self.assertEqual(self.rows()[0]["priority"], 50)
        self.assertTrue(self.rows()[0]["ready"])

    def test_no_cancellation_after_start(self):
        a = self.new()
        self.move(a, "approve")
        self.move(a, "start", "gameplay-programmer")
        with self.assertRaises(ValueError):
            self.move(a, "cancel")
