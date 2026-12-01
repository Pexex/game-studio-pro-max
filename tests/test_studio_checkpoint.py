import tempfile
import unittest
from pathlib import Path

from tools.studio_checkpoint import checkpoint_path, save, resume, render
from tools.studio_tasks import create, transition, read, task_path


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.vault = Path(self.temp.name)
        self.plan = {"task": "Prototype", "acceptance": "Evidence", "owner": "gameplay-programmer",
                     "reviewer": "qa-engineer", "status": "proposed", "cost_policy": "free-only",
                     "approval_required": True}
        self.task = create(self.vault, "demo", self.plan)["id"]
        self.notes = {"summary": "Prototype not started", "decisions": [], "files": [], "tests": [],
                      "blockers": [], "context_refs": ["PROJECT_STATE.md"], "next_step": "Request approval"}

    def save(self, **kwargs):
        return save(self.vault, "demo", self.task, self.notes, **kwargs)

    def resume(self, record):
        return resume(self.vault, "demo", self.task, record["id"])

    def test_roundtrip_and_no_authority(self):
        record = self.save()
        result = self.resume(record)
        self.assertEqual(result["checkpoint"], record)
        self.assertFalse(result["stale"])
        self.assertEqual(result["authorization"], "none")
        self.assertEqual(read(task_path(self.vault, "demo", self.task))["status"], "proposed")

    def test_detect_changed_task(self):
        record = self.save()
        transition(self.vault, "demo", self.task, "approve", "executive-producer", "Approved")
        result = self.resume(record)
        self.assertTrue(result["stale"])
        self.assertEqual(result["current_status"], "approved")

    def test_unique_snapshots(self):
        a, b = self.save(), self.save()
        self.assertNotEqual(a["id"], b["id"])
        self.assertEqual(self.resume(a)["checkpoint"], a)

    def test_budget_fails_without_truncation(self):
        self.notes["summary"] = "x" * 8000
        with self.assertRaises(ValueError): self.save(char_budget=2000)
        self.assertEqual(list(self.vault.rglob("CP-*.md")), [])

    def test_invalid_fields(self):
        self.notes["tests"] = "not a list"
        with self.assertRaises(ValueError): self.save()
        self.notes["tests"] = []
        self.notes["next_step"] = " "
        with self.assertRaises(ValueError): self.save()

    def test_path_and_inconsistency(self):
        record = self.save()
        with self.assertRaises(ValueError): checkpoint_path(self.vault, "demo", self.task, "../bad")
        path = checkpoint_path(self.vault, "demo", self.task, record["id"])
        path.write_text(render(record).replace("type: studio-checkpoint", "type: other"))
        with self.assertRaises(ValueError): self.resume(record)

    def test_resume_checks_live_dependencies(self):
        parent = create(self.vault, "demo", self.plan)["id"]
        self.task = create(self.vault, "demo", {**self.plan, "depends_on": [parent]})["id"]
        result = self.resume(self.save())
        self.assertEqual(result["current_blockers"], [{"id": parent, "status": "proposed"}])
