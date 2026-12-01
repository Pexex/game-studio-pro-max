import tempfile
import unittest
from pathlib import Path
from tools.studio_tasks import create, read, task_path, transition


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.vault = Path(self.tmp.name)
        self.plan = {"task": "Prototype", "acceptance": "Test passes", "owner": "gameplay-programmer",
                     "reviewer": "qa-engineer", "status": "proposed", "cost_policy": "free-only", "approval_required": True}
        self.task = create(self.vault, "demo", self.plan)
        self.id = self.task["id"]

    def move(self, action, actor, note="Evidence"):
        return transition(self.vault, "demo", self.id, action, actor, note)

    def test_full_lifecycle(self):
        self.move("approve", "executive-producer")
        self.move("start", "gameplay-programmer")
        self.move("submit", "gameplay-programmer")
        self.move("accept", "qa-engineer")
        result = self.move("close", "executive-producer")
        self.assertEqual(result["status"], "done")
        self.assertEqual(len(result["events"]), 6)
        self.assertEqual(read(task_path(self.vault, "demo", self.id)), result)

    def test_wrong_actor_and_skip(self):
        with self.assertRaises(ValueError): self.move("start", "gameplay-programmer")
        with self.assertRaises(ValueError): self.move("approve", "studio-director")
        self.assertEqual(read(task_path(self.vault, "demo", self.id))["status"], "proposed")

    def test_review_reject_then_resubmit(self):
        self.move("approve", "executive-producer")
        self.move("start", "gameplay-programmer")
        self.move("submit", "gameplay-programmer")
        with self.assertRaises(ValueError): self.move("accept", "gameplay-programmer")
        with self.assertRaises(ValueError): self.move("close", "executive-producer")
        self.assertEqual(self.move("reject", "qa-engineer")["status"], "in_progress")
        self.move("submit", "gameplay-programmer")
        self.move("accept", "qa-engineer")
        self.move("close", "executive-producer")

    def test_simple_without_review(self):
        self.plan["reviewer"] = None
        self.id = create(self.vault, "demo", self.plan)["id"]
        self.move("approve", "executive-producer")
        self.move("start", "gameplay-programmer")
        self.move("submit", "gameplay-programmer")
        self.assertEqual(self.move("close", "executive-producer")["status"], "done")

    def test_path_traversal_and_empty_note(self):
        with self.assertRaises(ValueError): task_path(self.vault, "../demo", self.id)
        with self.assertRaises(ValueError): task_path(self.vault, "demo", "../x")
        with self.assertRaises(ValueError): self.move("approve", "executive-producer", " ")

    def test_lock_and_tamper(self):
        path = task_path(self.vault, "demo", self.id)
        lock = path.with_suffix(".lock")
        lock.touch()
        with self.assertRaises(FileExistsError): self.move("approve", "executive-producer")
        lock.unlink()
        path.write_text(path.read_text().replace("status: proposed", "status: done"))
        with self.assertRaises(ValueError): read(path)

    def test_reject_paid_or_self_review(self):
        for changes in ({"cost_policy": "paid"}, {"reviewer": "gameplay-programmer"}):
            with self.assertRaises(ValueError): create(self.vault, "demo", {**self.plan, **changes})
