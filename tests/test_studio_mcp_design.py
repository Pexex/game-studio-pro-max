import unittest
from tools.studio_intelligence import ROOT
from tools.studio_mcp_design import design_call


class DesignToolTests(unittest.TestCase):
    def test_atlas_pagination(self):
        result = design_call(ROOT, "studio_atlas", {"kind": "mechanics", "limit": 2})
        self.assertEqual(result["total"], 73)
        self.assertEqual(len(result["items"]), 2)
        self.assertEqual(result["next_offset"], 2)

    def test_composition_views_and_digest(self):
        args = {"genres": ["narrative-adventure"], "limit": 1}
        result = design_call(ROOT, "studio_compose", args)
        self.assertEqual(result["authorization"], "none")
        self.assertGreater(result["view_counts"]["tasks"], 1)
        page = design_call(ROOT, "studio_compose", args | {"offset": 1, "expected_sha256": result["sha256"]})
        self.assertNotEqual(result["items"], page["items"])
        resources = design_call(ROOT, "studio_compose", args | {"view": "resources", "expected_sha256": result["sha256"]})
        self.assertGreater(resources["total"], 0)
        with self.assertRaises(ValueError):
            design_call(ROOT, "studio_compose", args | {"expected_sha256": "0"*64})

    def test_reference_pagination_and_role(self):
        args = {"kind": "roles", "id": "gameplay-programmer", "chars": 20}
        result = design_call(ROOT, "studio_reference", args)
        self.assertEqual(len(result["text"]), 20)
        page = design_call(ROOT, "studio_reference", args | {"offset": 20, "expected_sha256": result["sha256"]})
        self.assertEqual(page["offset"], 20)
        with self.assertRaises(ValueError):
            design_call(ROOT, "studio_reference", args | {"expected_sha256": "0"*64})
        with self.assertRaises(ValueError):
            design_call(ROOT, "studio_reference", args | {"id": "../AGENTS"})

    def test_integration_proposal(self):
        result = design_call(ROOT, "studio_integrate", {"mechanics": ["inventory"]})
        self.assertEqual(result["engine"], "godot")
        self.assertEqual(result["authorization"], "none")
        self.assertGreater(result["counts"]["reference-verified"], 0)
        self.assertTrue(result["evidence"]["matches"])
