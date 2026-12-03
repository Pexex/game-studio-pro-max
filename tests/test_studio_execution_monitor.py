import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_budget import paths, save
from tools.studio_execution_monitor import plan, Monitor


class ExecutionMonitorTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        (self.vault / "03-Projects" / self.project).mkdir(parents=True)
        directory, self.policy_path, self.ledger, _ = paths(self.vault, self.project)
        directory.mkdir()
        self.policy = dict(schema_version=1, project_tokens=10000, task_tokens=6000,
                           role_tokens=6000, owner_attempt_tokens=4000, review_attempt_tokens=2000,
                           project_review_reserve=2000, task_review_reserve=1000, max_attempts_per_phase=3)
        self.policy_path.write_text(json.dumps(self.policy), encoding="utf-8")
        self.row = dict(dispatch_id="DSP-"+"a"*64, task_id="TASK-"+"a"*32,
                        phase="owner", role="gameplay-programmer", model="fixture", effort="low",
                        reserved_tokens=4000, status="reserved", total_tokens=None,
                        created="fixture", settled=None)
        save(self.ledger, [self.row])
        self.limits = dict(max_tokens=3000, max_seconds=60, max_advances=3)

    def plan(self, **limits):
        return plan(self.vault, self.project, self.row["dispatch_id"], "thread-1",
                    self.limits | limits)

    def monitor(self, **limits):
        p = self.plan(**limits)
        return Monitor(p, p["plan_sha256"])

    @staticmethod
    def counts(n):
        return dict(inputTokens=n, cachedInputTokens=n//2, outputTokens=0,
                    reasoningOutputTokens=0, totalTokens=n)

    def data(self, steps, stopped=False, thread="thread-1"):
        running = 0
        events = []
        for step in steps:
            running += step
            # fixtures use even increments so cache subsets add exactly
            events.append(dict(method="thread/tokenUsage/updated",
                params=dict(threadId=thread, turnId="turn-1", tokenUsage=dict(
                    last=self.counts(step), total=self.counts(running)))))
        return dict(schema_version=1, host="codex", dispatch_id=self.row["dispatch_id"],
                    thread_id=thread, client_version="fixture", session_stopped=stopped,
                    scope_confirmed=True, baseline=self.counts(0), events=events)

    def observe(self, monitor, steps, elapsed=1, **kwargs):
        return monitor.observe(self.data(steps, **kwargs), "0"*64, elapsed)

    def test_plan_read_only_and_confirmation(self):
        before = self.ledger.read_bytes()
        p = self.plan()
        self.assertEqual(p, self.plan())
        self.assertEqual(before, self.ledger.read_bytes())
        with self.assertRaises(ValueError):
            Monitor(p, "0"*64)
        with self.assertRaises(ValueError):
            self.plan(max_tokens=4001)
        with self.assertRaises(ValueError):
            self.plan(max_seconds=True)

    def test_token_threshold_and_overshoot(self):
        m = self.monitor()
        self.assertEqual(self.observe(m, [2000])["status"], "continue-candidate")
        r = self.observe(m, [2000, 2200], elapsed=2)
        self.assertEqual(r["status"], "stop-required")
        self.assertEqual(r["remaining_observed_tokens"], -1200)
        self.assertFalse(r["native_interrupt_sent"])

    def test_advance_threshold_not_request_count(self):
        m = self.monitor(max_advances=2)
        r = self.observe(m, [100, 100])
        self.assertIn("advance-limit-reached", r["reasons"])
        self.assertEqual(r["positive_advances"], 2)

    def test_clock_tick_and_latched_stop(self):
        m = self.monitor()
        self.observe(m, [100])
        self.assertIn("elapsed-limit-reached", m.tick(60)["reasons"])
        self.assertIn("invalid-or-regressing-clock", m.tick(10)["reasons"])

    def test_missing_telemetry_unknown_not_zero(self):
        r = self.monitor().tick(1)
        self.assertIsNone(r["observed_total_tokens"])
        self.assertIn("usage-unavailable", r["reasons"])

    def test_mismatch_and_counter_regression_stop(self):
        m = self.monitor()
        self.observe(m, [2000])
        r = self.observe(m, [1000], elapsed=2)
        self.assertIn("invalid-or-mismatched-telemetry", r["reasons"])
        self.assertEqual(r["observed_total_tokens"], 2000)
        m = self.monitor()
        r = self.observe(m, [100], thread="other")
        self.assertEqual(r["status"], "stop-required")
        self.assertIsNone(r["observed_total_tokens"])

    def test_duplicate_snapshots_not_additive(self):
        m = self.monitor()
        self.observe(m, [1000])
        r = self.observe(m, [1000], elapsed=2)
        self.assertEqual(r["observed_total_tokens"], 1000)
        self.assertEqual(r["positive_advances"], 1)

    def test_gap_latches_stop(self):
        m = self.monitor()
        data = self.data([100, 100])
        data["events"].pop(0)
        r = m.observe(data, "0"*64, 1)
        self.assertIn("telemetry-gap", r["reasons"])

    def test_stop_confirmation_not_settlement(self):
        before = self.ledger.read_bytes()
        m = self.monitor()
        self.observe(m, [3000])
        r = self.observe(m, [3000, 200], elapsed=2, stopped=True)
        self.assertEqual(r["status"], "stopped-awaiting-settlement")
        self.assertTrue(r["stop_confirmed_by_operator"])
        self.assertFalse(r["ledger_changed"])
        self.assertEqual(before, self.ledger.read_bytes())

    def test_no_reservation_refuses_plan(self):
        save(self.ledger, [dict(self.row, status="completed", total_tokens=1000, settled="fixture")])
        with self.assertRaises(ValueError):
            self.plan()
