import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from tests.platform_helpers import symlink_or_skip

from tools.studio_integrate import ROOT, LAB, blob_id, closure, evidence_status, plan, markdown


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def load(name):
            return json.loads((ROOT / "core/library" / name).read_text(encoding="utf-8"))
        cls.catalog = load("catalog.json")
        cls.implementations = load("implementations.json")
        cls.manifest = load("godot_evidence.json")

    def propose(self, selected=(), **kwargs):
        return plan(ROOT, self.catalog, self.implementations, self.manifest, selected, **kwargs)

    def test_evidence_matches_baseline(self):
        self.assertTrue(evidence_status(ROOT, self.manifest)["matches"])
        self.assertEqual(len(self.manifest["entries"]), 29)

    def test_narrative_pilot(self):
        r = self.propose(genres=["narrative-adventure"], selected=["inventory"])
        self.assertEqual(r["counts"]["reference-verified"], 5)
        self.assertEqual(r["counts"]["pattern-only"], 1)
        self.assertEqual(r["authorization"], "none")
        self.assertTrue(r["approval_required"])
        self.assertEqual(len(r["reference_tests"]), 3)
        self.assertIn("save-checkpoint", markdown(r))

    def test_sports_scope(self):
        r = self.propose(["projectile-ballistics"], genres=["sports-simulator"])
        self.assertEqual(r["counts"]["reference-verified"], 5)
        self.assertEqual(r["counts"]["pattern-only"], 2)
        movement = next(t for t in r["tasks"] if t["id"] == "movement")
        self.assertIn("not 3D", movement["scope"])
        self.assertIn("not general", next(t for t in r["tasks"] if t["id"] == "collision-response")["scope"])

    def test_dependency_order_and_exclusion(self):
        r = self.propose(["crafting"])
        self.assertEqual([t["id"] for t in r["tasks"]], ["inventory", "crafting"])
        self.assertEqual(r["counts"]["reference-verified"], 2)
        self.assertEqual(len(r["reference_tests"]), 1)
        blocked = self.propose(["crafting"], exclude=["inventory"])
        self.assertEqual(blocked["integration_blockers"], [
            {"mechanic": "crafting", "requires": "inventory", "excluded": True}])

    def test_shared_component(self):
        r = self.propose(["card-costs", "action-points"])
        self.assertEqual(len(r["shared_components"]), 1)
        self.assertEqual(set(r["shared_components"][0]["mechanics"]), {"card-costs", "action-points"})
        self.assertEqual(len(r["component_files"]), len(set(r["component_files"])))

    def test_transitive_resource_closure(self):
        r = self.propose(["dialogue-choice"])
        self.assertIn(LAB + "/components/story_state.gd", r["component_files"])
        self.assertIn(LAB + "/demo/story_example.gd", r["reference_files"])

    def test_stale_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / LAB, root / LAB, ignore=shutil.ignore_patterns(".godot"))
            p = root / LAB / "components/health.gd"
            p.write_bytes(p.read_bytes() + b"\n# changed\n")
            r = plan(root, self.catalog, self.implementations, self.manifest, ["health-damage"])
            self.assertEqual(r["counts"]["evidence-stale"], 1)
            self.assertIn(LAB + "/components/health.gd", r["evidence"]["changed_files"])

    def test_new_resource_invalidates_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / LAB, root / LAB, ignore=shutil.ignore_patterns(".godot"))
            p = root / LAB / "components/new.gd"
            p.write_text("extends RefCounted\n", encoding="utf-8")
            self.assertIn(LAB + "/components/new.gd", evidence_status(root, self.manifest)["changed_files"])

    def test_candidate_and_mapping_mismatch(self):
        rows = copy.deepcopy(self.implementations)
        row = next(i for i in rows["implementations"] if i["mechanic"] == "health-damage")
        row["status"] = "candidate-unexecuted"
        self.assertEqual(plan(ROOT, self.catalog, rows, self.manifest, ["health-damage"])["counts"]["candidate"], 1)
        row["status"] = "headless-verified"
        row["demo"] = None
        self.assertEqual(plan(ROOT, self.catalog, rows, self.manifest, ["health-damage"])["counts"]["candidate"], 1)

    def test_bad_catalog_and_paths(self):
        rows = copy.deepcopy(self.implementations)
        rows["implementations"].append(rows["implementations"][0])
        with self.assertRaises(ValueError):
            plan(ROOT, self.catalog, rows, self.manifest, ["health-damage"])
        for name in ["../escape.gd", LAB + "/../escape.gd", LAB + "/missing.gd"]:
            with self.assertRaises(ValueError):
                closure(ROOT, [name])

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / LAB).mkdir(parents=True)
            target = root / "outside.gd"
            target.write_text("extends RefCounted\n", encoding="utf-8")
            symlink_or_skip(self, root / LAB / "link.gd", target)
            with self.assertRaises(ValueError):
                closure(root, [LAB + "/link.gd"])

    def test_non_resource_strings_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / LAB).mkdir(parents=True)
            p = root / LAB / "example.gd"
            p.write_text('extends RefCounted\nvar bad_path = "res://bad"\n', encoding="utf-8")
            self.assertEqual(closure(root, [LAB + "/example.gd"]), [LAB + "/example.gd"])
            p.write_text('extends RefCounted\nconst Missing = preload("res://missing.gd")\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                closure(root, [LAB + "/example.gd"])

    def test_blob_id(self):
        self.assertEqual(blob_id(b""), "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")


if __name__ == "__main__":
    unittest.main()
