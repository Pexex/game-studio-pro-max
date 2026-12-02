import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_memory import propose, review, query, audit, registry_path, required_sources
from tools.studio_tasks import create, transition, task_path
from tools.studio_pack import make_pack
from tools.studio_context import markdown_files
from tools.studio_context_router import rank_notes
from tools.studio_mcp import Hub


class MemoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.vault = Path(temp.name)
        self.project = "fixture"
        self.plan = dict(task="Inventory", acceptance="Evidence", owner="gameplay-programmer",
                         reviewer="qa-engineer", status="proposed", cost_policy="free-only",
                         approval_required=True, context_paths=["core/agents/gameplay-programmer.md",
                         "core/agents/qa-engineer.md"])
        self.task = create(self.vault, self.project, self.plan)["id"]
        self.root = task_path(self.vault, self.project, self.task).parent.parent
        (self.root / "State.md").write_text("Project state", encoding="utf-8")
        self.step("approve", "executive-producer")
        self.step("start", "gameplay-programmer")
        self.payload = dict(kind="decision", topic="inventory-capacity", claim="Use twenty slots",
                            evidence=["tests/inventory: capacity fixture"], supersedes=None)

    def step(self, action, actor):
        transition(self.vault, self.project, self.task, action, actor, "fixture")

    def close(self):
        self.step("submit", "gameplay-programmer")
        self.step("accept", "qa-engineer")
        self.step("close", "executive-producer")

    def propose(self, **kwargs):
        return propose(self.vault, self.project, self.task, "gameplay-programmer", self.payload | kwargs)

    def approve(self, row):
        return review(self.vault, self.project, row["id"], "approve", "executive-producer", "Reviewed fixture evidence")

    def test_proposal_not_active_and_source_gate(self):
        row = self.propose()
        self.assertEqual(query(self.vault, self.project)["items"], [])
        with self.assertRaises(ValueError):
            self.approve(row)
        self.close()
        self.approve(row)
        self.assertEqual(query(self.vault, self.project)["items"][0]["id"], row["id"])

    def test_role_and_evidence_gates(self):
        with self.assertRaises(ValueError):
            propose(self.vault, self.project, self.task, "music-designer", self.payload)
        with self.assertRaises(ValueError):
            self.propose(evidence=[])
        row = self.propose()
        self.close()
        with self.assertRaises(ValueError):
            review(self.vault, self.project, row["id"], "approve", "gameplay-programmer", "Self approval")

    def test_hypothesis_never_active(self):
        row = self.propose(kind="hypothesis", evidence=[])
        self.close()
        with self.assertRaises(ValueError):
            self.approve(row)
        self.assertEqual(query(self.vault, self.project)["total"], 0)

    def test_duplicate_and_conflict(self):
        row = self.propose()
        with self.assertRaises(ValueError):
            self.propose(claim="  USE TWENTY SLOTS ")
        competing = self.propose(claim="Use thirty slots")
        self.assertEqual(len(audit(self.vault, self.project)["competing_proposals"]), 1)
        self.close()
        self.approve(row)
        with self.assertRaises(ValueError):
            self.approve(competing)
        with self.assertRaises(ValueError):
            self.propose(claim="Use forty slots")

    def test_atomic_replacement_and_stale_required_memory(self):
        row = self.propose()
        self.close()
        self.approve(row)
        plan = self.plan | {"required_memory_ids": [row["id"]]}
        self.assertIn("Use twenty slots", required_sources(self.root, plan)[row["id"]])
        new = self.propose(claim="Use thirty slots", supersedes=row["id"])
        self.approve(new)
        self.assertEqual(query(self.vault, self.project)["items"][0]["id"], new["id"])
        self.assertEqual(audit(self.vault, self.project)["counts"]["superseded"], 1)
        with self.assertRaises(ValueError):
            required_sources(self.root, plan)

    def test_rejection_and_no_reapproval(self):
        row = self.propose()
        review(self.vault, self.project, row["id"], "reject", "executive-producer", "Not enough evidence")
        self.close()
        with self.assertRaises(ValueError):
            self.approve(row)
        self.assertEqual(audit(self.vault, self.project)["counts"]["rejected"], 1)

    def test_pack_approved_memory_only_and_budget(self):
        row = self.propose()
        plan = self.plan | {"required_memory_ids": [row["id"]]}
        with self.assertRaises(ValueError):
            make_pack(plan, self.root, ["State.md"], [])
        self.close()
        self.approve(row)
        pack = make_pack(plan, self.root, ["State.md"], [], 16000)
        self.assertIn("Use twenty slots", pack["context"])
        self.assertTrue(any(m["key"] == "memory:" + row["id"] and m["required"] for m in pack["manifest"]))
        with self.assertRaises(ValueError):
            make_pack(plan, self.root, ["State.md"], [], 1000)
        with self.assertRaises(ValueError):
            make_pack(self.plan, self.root, ["Shared Memory/Registry.md"], [])

    def test_mcp_and_ordinary_retrieval_exclude_raw_registry(self):
        row = self.propose()
        hub = Hub(self.vault, self.project)
        self.assertEqual(hub.call("studio_memory", {})["items"], [])
        self.assertEqual(hub.call("studio_search", {"query": "twenty"})["matches"], 0)
        self.assertNotIn(registry_path(self.root), markdown_files(self.vault))
        with self.assertRaises(ValueError):
            rank_notes(self.plan | {"context_note_roots": ["Shared Memory"]}, self.root)
        self.close()
        self.approve(row)
        before = registry_path(self.root).read_bytes()
        self.assertEqual(hub.call("studio_memory", {"memory_id": row["id"]})["total"], 1)
        self.assertEqual(registry_path(self.root).read_bytes(), before)

    def test_cross_project_and_invalid_ids(self):
        row = self.propose()
        create(self.vault, "other", self.plan)
        self.assertEqual(query(self.vault, "other", memory_id=row["id"])["total"], 0)
        with self.assertRaises(ValueError):
            required_sources(self.root, {"required_memory_ids": ["../secret"]})

    def test_lock_and_corrupt_registry(self):
        self.propose()
        path = registry_path(self.root)
        lock = path.with_suffix(".lock")
        lock.touch()
        with self.assertRaises(FileExistsError):
            self.propose(topic="other")
        lock.unlink()
        path.write_text("corrupt", encoding="utf-8")
        with self.assertRaises(ValueError):
            query(self.vault, self.project)

    def test_symlink_registry_refused(self):
        path = registry_path(self.root)
        path.parent.mkdir()
        try:
            path.symlink_to(self.root / "State.md")
        except OSError:
            self.skipTest("Symlinks unavailable")
        with self.assertRaises(ValueError):
            query(self.vault, self.project)

    def test_task_plan_gates_required_memory(self):
        row = self.propose()
        plan = self.plan | {"required_memory_ids": [row["id"]]}
        with self.assertRaises(ValueError):
            create(self.vault, self.project, plan)
        self.close()
        self.approve(row)
        pending = create(self.vault, self.project, plan)["id"]
        new = self.propose(claim="Use thirty slots", supersedes=row["id"])
        self.approve(new)
        with self.assertRaises(ValueError):
            transition(self.vault, self.project, pending, "approve", "executive-producer", "fixture")
