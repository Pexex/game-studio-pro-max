import unittest

from tools.studio_context_governor import validate_limits, context_report, require_context
from tools.studio_checkpoint import digest


class ContextGovernorTests(unittest.TestCase):
    def packet(self):
        pack = dict(context="évidence", context_chars=8, manifest=[
            dict(key="plan:task", status="included", required=True, sha256="a"*64),
            dict(key="vault:a.md", status="included", required=True, sha256="a"*64),
            dict(key="vault:b.md", status="duplicate", required=False, sha256="a"*64)])
        c = dict(role="fixture", write_paths=[], parallel_scope=None,
                 context_chars=8, context_sha256=digest(pack),
                 context_limits=dict(max_pack_chars=1000, max_brief_bytes=10000,
                                     max_sources=2, max_result_bytes=1000))
        return dict(contract=c, context=pack, instructions="Evidence",
                    dispatch_id="DSP-"+digest(c))

    def rehash(self, p):
        p["contract"]["context_sha256"] = digest(p["context"])
        p["dispatch_id"] = "DSP-"+digest(p["contract"])

    def test_metrics_and_duplicate_bodies(self):
        p = self.packet()
        report = context_report(p)
        self.assertEqual(report["metrics"]["required_sources"], 2)
        self.assertEqual(report["metrics"]["optional_omitted"], 1)
        self.assertEqual(report["metrics"]["included_duplicate_bodies"], 1)
        self.assertEqual(report["metrics"]["pack_utf8_bytes"], 9)
        self.assertIsNone(report["native_token_count"])
        self.assertEqual(require_context(p), report)

    def test_required_source_never_omitted(self):
        p = self.packet()
        p["context"]["manifest"][0]["status"] = "over_budget"
        self.rehash(p)
        with self.assertRaises(ValueError):
            require_context(p)

    def test_source_limit_refuses_instead_of_trimming(self):
        p = self.packet()
        p["contract"]["context_limits"]["max_sources"] = 1
        self.rehash(p)
        self.assertEqual(context_report(p)["violations"], ["max_sources"])
        with self.assertRaises(ValueError):
            require_context(p)

    def test_inconsistent_pack_refused(self):
        p = self.packet()
        p["context"]["context"] = "changed"
        with self.assertRaises(ValueError):
            require_context(p)

    def test_legacy_and_validation(self):
        self.assertIsNone(require_context({"contract": {}}))
        for v in (None, {}, {"max_pack_chars": 1000}, {"max_sources": True}):
            with self.subTest(v=v), self.assertRaises(ValueError):
                validate_limits(v)
