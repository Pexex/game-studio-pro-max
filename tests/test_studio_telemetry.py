import copy
import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_telemetry import analyze, read_export


def counts(i, c, o, r):
    return dict(inputTokens=i, cachedInputTokens=c, outputTokens=o,
                reasoningOutputTokens=r, totalTokens=i+o)


def event(total, last, turn="turn-1", thread="thread-1"):
    return dict(method="thread/tokenUsage/updated",
                params=dict(threadId=thread, turnId=turn, tokenUsage=dict(total=total, last=last)))


class TelemetryTests(unittest.TestCase):
    def setUp(self):
        self.a = counts(100, 70, 20, 5)
        self.b = counts(150, 100, 30, 7)
        self.inc = counts(50, 30, 10, 2)
        self.data = dict(schema_version=1, host="codex", dispatch_id="DSP-"+"a"*64,
                         thread_id="thread-1", client_version="fixture-1",
                         baseline=counts(0, 0, 0, 0), session_stopped=True,
                         scope_confirmed=True, events=[event(self.a, self.a), event(self.b, self.inc)])

    def run_data(self):
        return analyze(self.data, "0"*64)

    def test_cumulative_not_summed_and_subsets(self):
        result = self.run_data()
        self.assertEqual(result["usage_candidate"], dict(input_tokens=150, cached_input_tokens=100,
            output_tokens=30, reasoning_tokens=7, total_tokens=180))
        self.assertEqual(result["coverage"]["positive_advances"], 2)
        self.assertFalse(result["ledger_changed"])

    def test_duplicate_notifications_not_charged(self):
        self.data["events"].insert(1, copy.deepcopy(self.data["events"][0]))
        result = self.run_data()
        self.assertEqual(result["observed_usage"]["total_tokens"], 180)
        self.assertEqual(result["coverage"]["duplicate_or_baseline_replays"], 1)

    def test_nonzero_baseline(self):
        self.data["baseline"] = self.a
        result = self.run_data()
        self.assertEqual(result["usage_candidate"]["total_tokens"], 60)

    def test_gap_reported_without_candidate(self):
        self.data["events"] = [event(self.b, self.inc)]
        result = self.run_data()
        self.assertEqual(result["observed_usage"]["total_tokens"], 180)
        self.assertIsNone(result["usage_candidate"])
        self.assertEqual(result["coverage"]["gap_advances"], 1)

    def test_unconfirmed_scope_or_stop(self):
        for key in ("scope_confirmed", "session_stopped"):
            with self.subTest(key=key):
                self.data[key] = False
                self.assertIsNone(self.run_data()["usage_candidate"])
                self.data[key] = True

    def test_mixed_thread_refused(self):
        self.data["events"].append(event(self.b, self.inc, thread="other"))
        with self.assertRaises(ValueError):
            self.run_data()

    def test_counter_reset_refused(self):
        self.data["events"].reverse()
        with self.assertRaises(ValueError):
            self.run_data()

    def test_invalid_subsets_and_types(self):
        for k, v in (("cachedInputTokens", 101), ("reasoningOutputTokens", 21),
                     ("totalTokens", 999), ("inputTokens", True), ("cacheWriteInputTokens", 2)):
            with self.subTest(key=k):
                old = dict(self.a)
                self.a[k] = v
                with self.assertRaises(ValueError):
                    self.run_data()
                self.a.clear()
                self.a.update(old)

    def test_conflicting_duplicate_refused(self):
        self.data["events"].append(event(self.b, self.a))
        with self.assertRaises(ValueError):
            self.run_data()

    def test_increment_exceeding_advance_refused(self):
        self.data["events"][1]["params"]["tokenUsage"]["last"] = self.a
        with self.assertRaises(ValueError):
            self.run_data()

    def test_read_export_digest_and_duplicate_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "selected.json"
            path.write_text(json.dumps(self.data), encoding="utf-8")
            loaded, sha = read_export(path)
            self.assertEqual(len(sha), 64)
            self.assertEqual(analyze(loaded, sha)["source_sha256"], sha)
            path.write_text('{"host":"codex","host":"other"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                read_export(path)
