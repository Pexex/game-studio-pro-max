import json
import unittest
from tools.studio_director import plan, ROUTES, ROOT

class DirectorTests(unittest.TestCase):
    def test_all_routes(self):
        for domain in ROUTES:
            with self.subTest(domain=domain):
                p = plan("Prototype", domain, "Playable test", True)
                self.assertNotEqual(p["owner"], p["reviewer"])
                self.assertEqual(p["status"], "proposed")
                self.assertTrue(p["approval_required"])
    def test_simple(self):
        self.assertIsNone(plan("Audit", "context", "Report")["reviewer"])
    def test_empty(self):
        with self.assertRaises(ValueError):
            plan("", "ui", "Report")
    def test_all_non_coordinator_roles_routable(self):
        registry = json.loads((ROOT / "core/agents/registry.json").read_text(encoding="utf-8"))
        expected = {role["id"] for role in registry["roles"]} - {"studio-director"}
        self.assertEqual({route[0] for route in ROUTES.values()}, expected)
    def test_distinct_review_for_qa_director_and_engineer(self):
        self.assertEqual(plan("Audit", "qa-director", "Report", True)["reviewer"], "qa-engineer")
        self.assertEqual(plan("Audit", "qa-engineer", "Report", True)["reviewer"], "qa-director")
