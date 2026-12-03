import copy
import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_budget import paths, report, save, state, evaluate, settle
from tools.studio_reconciliation import reconcile
from tools.studio_checkpoint import digest


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        (self.vault / "03-Projects" / self.project).mkdir(parents=True)
        directory, self.policy_file, self.ledger, self.lock = paths(self.vault, self.project)
        directory.mkdir()
        self.policy = dict(schema_version=1, project_tokens=10000, task_tokens=6000,
                           role_tokens=6000, owner_attempt_tokens=4000, review_attempt_tokens=2000,
                           project_review_reserve=2000, task_review_reserve=1000, max_attempts_per_phase=3)
        self.policy_file.write_text(json.dumps(self.policy), encoding="utf-8")
        self.row = dict(dispatch_id="DSP-"+"a"*64, task_id="TASK-"+"a"*32,
                        phase="owner", role="gameplay-programmer", model="fixture",
                        effort="low", reserved_tokens=4000, status="completed",
                        total_tokens=None, created="fixture", settled="fixture")
        save(self.ledger, [self.row])
        self.source = self.vault / "usage.json"
        self.data = dict(schema_version=1, host="codex", dispatch_id=self.row["dispatch_id"],
                         thread_id="thread-1", client_version="fixture", session_stopped=True,
                         scope_confirmed=True, baseline=self.counts(0), events=[])
        self.set_usage(12000)

    @staticmethod
    def counts(n):
        return dict(inputTokens=n, cachedInputTokens=n//2, outputTokens=0,
                    reasoningOutputTokens=0, totalTokens=n)

    def set_usage(self, n):
        count = self.counts(n)
        self.data["events"] = [dict(method="thread/tokenUsage/updated", params=dict(
            threadId=self.data["thread_id"], turnId="turn-1", tokenUsage=dict(last=count,total=count)))]
        self.source.write_text(json.dumps(self.data), encoding="utf-8")

    def preview(self):
        return reconcile(self.vault, self.project, self.source)

    def apply(self, preview=None, **kwargs):
        args = dict(apply=True, actor="executive-producer", approval_ref="approval-1",
                    confirm_sha256=(preview or self.preview())["preview_sha256"]) | kwargs
        return reconcile(self.vault, self.project, self.source, **args)

    def test_preview_and_overrun_atomic_history(self):
        original, policy = self.ledger.read_bytes(), self.policy_file.read_bytes()
        p = self.preview()
        self.assertEqual(p["project_accounted_after"], 12000)
        self.assertEqual(p["project_remaining_after"], -2000)
        self.assertEqual(self.ledger.read_bytes(), original)
        self.assertEqual(p, self.preview())
        result = self.apply(p)
        self.assertTrue(result["ledger_changed"])
        _, rows = state(self.vault, self.project)
        row = rows[0]
        self.assertEqual(row["total_tokens"], 12000)
        self.assertEqual(row["settled"], self.row["settled"])
        self.assertEqual(row["reserved_tokens"], 4000)
        self.assertEqual(row["reconciliation"]["original_row_sha256"], digest(self.row))
        self.assertEqual(self.policy_file.read_bytes(), policy)
        self.assertEqual(report(self.vault, self.project)["totals"]["unknown_settled_attempts"], 0)
        decision = evaluate(self.policy, rows, "TASK-"+"b"*32, "owner", "gameplay-programmer", True)
        self.assertEqual(decision["status"], "blocked")
        self.assertIn("project-budget", decision["reasons"])

    def test_lower_usage_releases_only_evidenced_difference(self):
        self.set_usage(1000)
        self.apply()
        self.assertEqual(report(self.vault, self.project)["totals"]["accounted_tokens"], 1000)

    def test_exact_replay_no_write_and_conflict_rejected(self):
        p = self.preview()
        self.apply(p)
        before = self.ledger.read_bytes()
        self.assertEqual(self.apply(p)["status"], "already-reconciled")
        self.assertEqual(self.ledger.read_bytes(), before)
        self.set_usage(11000)
        with self.assertRaises(ValueError):
            self.preview()

    def test_wrong_actor_or_digest_or_reference(self):
        p = self.preview()
        before = self.ledger.read_bytes()
        for kwargs in (dict(actor="studio-director"), dict(confirm_sha256="0"*64), dict(approval_ref="")):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.apply(p, **kwargs)
        self.assertEqual(self.ledger.read_bytes(), before)

    def test_policy_and_evidence_stale(self):
        p = self.preview()
        self.set_usage(11000)
        with self.assertRaises(ValueError):
            self.apply(p)
        p = self.preview()
        self.policy_file.write_text(json.dumps(dict(self.policy, project_tokens=20000)), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.apply(p)

    def test_ledger_changed_or_active_reservation(self):
        p = self.preview()
        second = dict(self.row, dispatch_id="DSP-"+"b"*64)
        save(self.ledger, [self.row, second])
        with self.assertRaises(ValueError):
            self.apply(p)
        second.update(status="reserved", settled=None)
        save(self.ledger, [self.row, second])
        with self.assertRaises(ValueError):
            self.preview()

    def test_known_usage_and_incomplete_export_refused(self):
        save(self.ledger, [dict(self.row, total_tokens=2000)])
        with self.assertRaises(ValueError):
            self.preview()
        save(self.ledger, [self.row])
        self.data["scope_confirmed"] = False
        self.set_usage(1000)
        with self.assertRaises(ValueError):
            self.preview()

    def test_thread_reuse_and_unknown_dispatch_refused(self):
        second = dict(self.row, dispatch_id="DSP-"+"b"*64)
        save(self.ledger, [self.row, second])
        self.apply()
        self.data["dispatch_id"] = second["dispatch_id"]
        self.set_usage(15000)
        with self.assertRaises(ValueError):
            self.preview()
        self.data["dispatch_id"] = "DSP-"+"c"*64
        self.data["thread_id"] = "thread-2"
        self.set_usage(15000)
        with self.assertRaises(ValueError):
            self.preview()

    def test_version_two_survives_normal_settlement(self):
        self.apply()
        _, rows = state(self.vault, self.project)
        second = dict(self.row, dispatch_id="DSP-"+"b"*64, status="reserved", settled=None)
        save(self.ledger, rows+[second])
        settle(self.vault, self.project, second["dispatch_id"], "completed", 1000)
        raw = json.loads(self.ledger.read_text(encoding="utf-8"))
        self.assertEqual(raw["schema_version"], 2)
        self.assertEqual(raw["attempts"][0], rows[0])
        self.assertEqual(report(self.vault, self.project)["totals"]["accounted_tokens"], 13000)

    def test_tampered_history_refused(self):
        self.apply()
        raw = json.loads(self.ledger.read_text(encoding="utf-8"))
        raw["attempts"][0]["reserved_tokens"] = 1
        self.ledger.write_text(json.dumps(raw), encoding="utf-8")
        with self.assertRaises(ValueError):
            state(self.vault, self.project)

    def test_lock_refuses_apply(self):
        p = self.preview()
        self.lock.touch()
        with self.assertRaises(OSError):
            self.apply(p)
