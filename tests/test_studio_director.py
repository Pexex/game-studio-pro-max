import unittest
from tools.studio_director import plan, ROUTES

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
