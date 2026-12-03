import copy
import unittest

from tools.studio_calibration import plan, evaluate, PHASES


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        self.spec = dict(schema_version=1, host="codex", client_version="fixture",
                         axis="effort", controls_sha256="c"*64, repeats=1,
                         baseline=dict(model="fixture", effort="high", strategy="reviewed"),
                         candidate=dict(model="fixture", effort="low", strategy="reviewed"),
                         cases=[dict(id="case-"+str(i), fixture_sha256=format(i+100,"064x"),
                                     rubric_sha256="b"*64, criteria=["correct", "safe"]) for i in range(5)])
        self.p = plan(self.spec)
        self.obs = dict(schema_version=1, plan_sha256=self.p["plan_sha256"], trials=[])
        for i, t in enumerate(self.p["plan"]["trials"]):
            n = 1000 if t["arm"] == "baseline" else 600
            self.obs["trials"].append(dict(trial_id=t["trial_id"], fixture_sha256=next(c["fixture_sha256"] for c in self.spec["cases"] if c["id"]==t["case_id"]),
                rubric_sha256="b"*64, controls_sha256="c"*64, evidence_sha256=format(i+1,"064x"),
                approval_ref="approval-"+str(i), scope_complete=True, settings_match=True,
                isolation_confirmed=True, status="completed", criteria=dict(correct=True,safe=True),
                elapsed_seconds=10, retries=0, phases={k:self.usage(n if k=="owner" else 100 if k in ("director","reviewer") else 0)
                                                       for k in PHASES}))

    @staticmethod
    def usage(n):
        return dict(input_tokens=n, cached_input_tokens=n//2, output_tokens=0,
                    reasoning_tokens=0, total_tokens=n, requests=1 if n else 0)

    def report(self):
        return evaluate(self.spec, self.obs)

    def test_stable_plan_and_alternating_order(self):
        self.assertEqual(self.p, plan(self.spec))
        self.assertEqual([t["arm"] for t in self.p["plan"]["trials"][:4]],
                         ["baseline","candidate","candidate","baseline"])

    def test_complete_candidate_includes_coordination(self):
        r = self.report()
        self.assertEqual(r["status"], "candidate-for-further-reviewed-pilot")
        self.assertEqual(r["arms"]["baseline"]["tokens"]["sum"], 6000)
        self.assertEqual(r["arms"]["candidate"]["tokens"]["sum"], 4000)
        self.assertEqual(r["arms"]["candidate"]["coordination_tokens"]["sum"], 1000)
        self.assertEqual(r["observed_reduction_percent"], 33.33)
        self.assertFalse(r["policy_changed"])

    def test_missing_and_failed_not_filtered(self):
        self.obs["trials"].pop()
        self.obs["trials"][0]["status"] = "failed"
        r = self.report()
        self.assertIn("missing-planned-trials", r["reasons"])
        self.assertIn("quality-gate-not-met", r["reasons"])
        self.assertEqual(r["arms"]["baseline"]["failed_or_abandoned"], 1)
        self.assertIsNone(r["observed_reduction_percent"])

    def test_unknown_usage_not_zero(self):
        self.obs["trials"][0]["phases"]["director"]["total_tokens"] = None
        r = self.report()
        self.assertIsNone(r["arms"]["baseline"]["tokens"]["sum"])
        self.assertIn("incomplete-or-unverified-evidence", r["reasons"])

    def test_duplicate_evidence_or_trial_refused(self):
        rows = self.obs["trials"]
        rows[1]["evidence_sha256"] = rows[0]["evidence_sha256"]
        with self.assertRaises(ValueError):
            self.report()
        rows[1] = copy.deepcopy(rows[0])
        with self.assertRaises(ValueError):
            self.report()

    def test_mismatched_controls_and_plan_refused(self):
        self.obs["trials"][0]["controls_sha256"] = "d"*64
        with self.assertRaises(ValueError):
            self.report()
        self.obs["trials"][0]["controls_sha256"] = "c"*64
        self.obs["plan_sha256"] = "d"*64
        with self.assertRaises(ValueError):
            self.report()

    def test_one_axis_only(self):
        self.spec["candidate"]["model"] = "other"
        with self.assertRaises(ValueError):
            plan(self.spec)

    def test_unconfirmed_settings_and_rubric(self):
        self.obs["trials"][0]["settings_match"] = False
        self.obs["trials"][1]["criteria"]["safe"] = None
        r = self.report()
        self.assertEqual(r["status"], "no-promotion")
        self.assertIn("incomplete-or-unverified-evidence", r["reasons"])

    def test_retry_regression_blocks_candidate(self):
        self.obs["trials"][1]["retries"] = 1
        self.assertIn("paired-token-or-retry-regression", self.report()["reasons"])

    def test_impossible_counters_refused(self):
        self.obs["trials"][0]["phases"]["owner"]["cached_input_tokens"] = 1001
        with self.assertRaises(ValueError):
            self.report()

    def test_strategy_and_unexpected_phase(self):
        self.spec["axis"] = "strategy"
        self.spec["candidate"] = dict(model="fixture", effort="high", strategy="single")
        p = plan(self.spec)
        self.obs["plan_sha256"] = p["plan_sha256"]
        for t, row in zip(p["plan"]["trials"], self.obs["trials"]):
            row["trial_id"] = t["trial_id"]
            if t["arm"] == "candidate":
                row["phases"]["director"] = self.usage(0)
                row["phases"]["reviewer"] = self.usage(0)
        self.assertEqual(self.report()["status"], "candidate-for-further-reviewed-pilot")
        self.obs["trials"][1]["phases"]["reviewer"] = self.usage(100)
        with self.assertRaises(ValueError):
            self.report()

    def test_relabeling_same_fixture_not_distinct_cases(self):
        self.spec["cases"][1]["fixture_sha256"] = self.spec["cases"][0]["fixture_sha256"]
        with self.assertRaises(ValueError):
            plan(self.spec)
