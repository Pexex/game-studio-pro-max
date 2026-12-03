import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_context_router import propose, rank_notes, note_lists, suggest_skills
from tools.studio_pack import ROOT, delta, make_pack
from tools.studio_tasks import create, transition, task_path
from tools.studio_dispatch import prepare
from tools.studio_native_catalog import snapshot
from tools.studio_mcp import Hub


class ContextRouterTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.plan = dict(task="Implementar inventário com colisão 2d", acceptance="Inventário e colisão",
                         owner="gameplay-programmer", reviewer=None, status="proposed",
                         cost_policy="free-only", approval_required=True,
                         context_paths=["core/agents/gameplay-programmer.md",
                                        ".agents/skills/game-feel/SKILL.md"],
                         required_context_notes=["State.md", "Decisions/Rules.md"],
                         context_note_roots=["Systems", "Decisions"])
        self.task = create(self.vault, "fixture", self.plan)["id"]
        self.path = task_path(self.vault, "fixture", self.task)
        self.project = self.path.parent.parent
        self.put("State.md", "Current state")
        self.put("Decisions/Rules.md", "Binding inventory rules")
        self.put("Systems/Inventario.md", "Inventário colisão")
        self.put("Systems/Other.md", "Colisão")
        self.put("Systems/Audio.md", "Sound and music")
        self.put("Decisions/Old.md", "---\nstatus: superseded\n---\nInventário colisão")
        self.put("Systems/Private/Inventario.md", "Inventário colisão")
        self.put("Outside.md", "Inventário colisão")
        self.put("Systems/.hidden.md", "Inventário colisão")

    def put(self, name, body):
        p = self.project / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")

    def proposal(self, **kwargs):
        return propose(self.vault, "fixture", self.task, [], **kwargs)

    def test_rank_and_scope(self):
        result = self.proposal()
        self.assertEqual([r["path"] for r in result["suggested_optional_notes"]],
                         ["Systems/Inventario.md", "Systems/Other.md"])
        self.assertEqual(result["scan"]["inactive"], 1)
        self.assertEqual(result["required_notes"], self.plan["required_context_notes"])
        self.assertEqual(result["authorization"], "none")
        self.assertNotIn("text", result["suggested_optional_notes"][0])

    def test_no_declared_roots_no_scan(self):
        result = rank_notes(dict(self.plan, context_note_roots=[]), self.project)
        self.assertEqual(result["candidates"], [])
        self.assertEqual(result["scan"]["entries"], 0)

    def test_explicit_optional_priority_and_dedup(self):
        result = self.proposal(optional_notes=["Systems/Other.md", "State.md"])
        self.assertEqual(result["explicit_optional_notes"], ["Systems/Other.md"])
        self.assertEqual([r["path"] for r in result["suggested_optional_notes"]],
                         ["Systems/Inventario.md"])

    def test_mandatory_missing_refused(self):
        (self.project / "Decisions/Rules.md").unlink()
        with self.assertRaises(OSError):
            self.proposal()

    def test_root_and_note_traversal(self):
        for root in ("../", ".", "Systems/../Decisions", "Systems/Private"):
            with self.subTest(root=root), self.assertRaises(ValueError):
                rank_notes(dict(self.plan, context_note_roots=[root]), self.project)
        with self.assertRaises(ValueError):
            note_lists(self.plan, self.project, ["../other.md"])

    def test_symlink_excluded(self):
        alias = self.project / "Systems/Alias.md"
        try:
            alias.symlink_to(self.project / "Outside.md")
        except OSError:
            self.skipTest("Symlinks unavailable")
        self.assertNotIn("Systems/Alias.md", [r["path"] for r in self.proposal()["suggested_optional_notes"]])
        with self.assertRaises(ValueError):
            note_lists(self.plan, self.project, ["Systems/Alias.md"])

    def test_large_note_skipped(self):
        self.put("Systems/Large.md", "Inventário " * 10000)
        self.assertEqual(self.proposal()["scan"]["oversize_or_invalid"], 1)

    def test_role_skill_suggestions_preserve_approved(self):
        result = suggest_skills(self.plan)
        self.assertIn(".agents/skills/game-feel/SKILL.md", result["approved_skills"])
        self.assertIn("2d-gameplay", [r["id"] for r in result["suggested_skills"]])
        self.assertTrue(result["requires_plan_approval"])
        self.assertNotIn("combat-design", [r["id"] for r in result["suggested_skills"]])

    def test_dispatch_opt_in_and_mandatory(self):
        transition(self.vault, "fixture", self.task, "approve", "executive-producer", "fixture")
        transition(self.vault, "fixture", self.task, "start", "gameplay-programmer", "fixture")
        row = dict(model="fixture", effort="low", tier=4, effort_rank=1, cost_rank=1,
                   available=True, authorized=True, included=True)
        cat = snapshot("codex", "operator-picker", [{"model": "fixture", "effort": "low"}])
        kwargs = dict(host="codex", complexity="complex", risk="low", required_notes=[],
                      catalog=cat, policy={"host": "codex", "pairs": [row]})
        before = self.path.read_bytes()
        manual = prepare(self.vault, "fixture", self.task, **kwargs)
        auto = prepare(self.vault, "fixture", self.task, **kwargs, auto_context=True)
        self.assertIn("Binding inventory rules", manual["context"]["context"])
        self.assertNotIn("vault:Systems/Inventario.md", manual["context"]["context"])
        self.assertIn("vault:Systems/Inventario.md", auto["context"]["context"])
        self.assertNotIn("studio:.agents/skills/2d-gameplay/SKILL.md", auto["context"]["context"])
        self.assertLessEqual(auto["context"]["context_chars"], auto["contract"]["context_budget_chars"])
        self.assertEqual(self.path.read_bytes(), before)

    def test_mcp_route_and_required_notes(self):
        hub = Hub(self.vault, "fixture")
        args = {"task_id": self.task, "required_notes": []}
        self.assertEqual(hub.call("studio_context_route", args)["required_notes"], self.plan["required_context_notes"])
        pack = hub.call("studio_context", args | {"budget": 16000})
        self.assertIn("Binding inventory rules", pack["context"])

    def test_included_delta_distinguishes_skipped(self):
        old = {"manifest": [{"key": "vault:note.md", "sha256": "a", "status": "over_budget"}]}
        new = {"manifest": [{"key": "vault:note.md", "sha256": "a", "status": "included"}]}
        result = delta(old, new)
        self.assertEqual(result["unchanged"], ["vault:note.md"])
        self.assertEqual(result["included"]["added"], ["vault:note.md"])
        self.assertFalse(result["cache_verified"])
