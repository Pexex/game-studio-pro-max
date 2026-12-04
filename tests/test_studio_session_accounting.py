import copy
import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_budget import paths, save, state, report, settle
from tools.studio_session_accounting import reconcile_interval
from tools.studio_reconciliation import reconcile


class SessionAccountingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        (self.vault / "03-Projects" / self.project).mkdir(parents=True)
        directory, self.policy_file, self.ledger, self.lock = paths(self.vault, self.project)
        directory.mkdir()
        self.policy = dict(schema_version=1, project_tokens=20000, task_tokens=10000,
                           role_tokens=10000, owner_attempt_tokens=4000, review_attempt_tokens=2000,
                           project_review_reserve=2000, task_review_reserve=1000, max_attempts_per_phase=3)
        self.policy_file.write_text(json.dumps(self.policy), encoding="utf-8")
        self.rows = [dict(dispatch_id="DSP-"+c*64, task_id="TASK-"+c*32, phase="owner",
                          role="gameplay-programmer", model="fixture", effort="low",
                          reserved_tokens=4000, status="failed" if c=="a" else "completed",
                          total_tokens=None, created="fixture", settled="fixture") for c in ("a","b")]
        save(self.ledger, self.rows)
        self.source = self.vault / "selected.json"
        self.set_interval(0, 10000, 12000, "turn-1")

    @staticmethod
    def counts(n):
        return dict(inputTokens=n, cachedInputTokens=n//2, outputTokens=0,
                    reasoningOutputTokens=0, totalTokens=n)

    def set_interval(self, index, start, end, turn):
        t = dict(schema_version=1, host="codex", dispatch_id=self.rows[index]["dispatch_id"],
                 thread_id="thread-1", client_version="fixture", session_stopped=False,
                 scope_confirmed=True, baseline=self.counts(start),
                 events=[dict(method="thread/tokenUsage/updated", params=dict(
                     threadId="thread-1", turnId=turn, tokenUsage=dict(
                         last=self.counts(end-start), total=self.counts(end))))])
        self.data = dict(schema_version=1, mode="virtual-specialist", closed_turns_confirmed=True,
                         scope_disjoint_confirmed=True, turn_ids=[turn], telemetry=t)
        self.write()

    def write(self):
        self.source.write_text(json.dumps(self.data), encoding="utf-8")

    def preview(self):
        return reconcile_interval(self.vault,self.project,self.source)

    def apply(self, p=None, **kwargs):
        args = dict(apply=True, actor="executive-producer", approval_ref="approval-1",
                    confirm_sha256=(p or self.preview())["preview_sha256"]) | kwargs
        return reconcile_interval(self.vault,self.project,self.source,**args)

    def test_incremental_not_lifetime_and_failure_preserved(self):
        before, policy = self.ledger.read_bytes(), self.policy_file.read_bytes()
        p=self.preview()
        self.assertEqual(p["new_accounted_tokens"],2000)
        self.assertEqual(p["project_accounted_after"],6000)
        self.assertEqual(before,self.ledger.read_bytes())
        self.apply(p)
        _,rows=state(self.vault,self.project)
        self.assertEqual(rows[0]["status"],"failed")
        self.assertEqual(rows[0]["settled"],"fixture")
        self.assertEqual(self.policy_file.read_bytes(),policy)
        self.assertEqual(json.loads(self.ledger.read_text())["schema_version"],3)

    def test_adjacent_intervals_same_thread_and_replay(self):
        p=self.preview()
        self.apply(p)
        before=self.ledger.read_bytes()
        self.assertEqual(self.apply(p)["status"],"already-reconciled")
        self.assertEqual(before,self.ledger.read_bytes())
        self.set_interval(1,12000,15000,"turn-2")
        self.apply()
        self.assertEqual(report(self.vault,self.project)["totals"]["accounted_tokens"],5000)

    def test_overlap_rejected_even_different_turn(self):
        self.apply()
        self.set_interval(1,11000,14000,"turn-2")
        before=self.ledger.read_bytes()
        with self.assertRaises(ValueError):
            self.preview()
        self.assertEqual(before,self.ledger.read_bytes())

    def test_same_turn_rejected_even_disjoint_counters(self):
        self.apply()
        self.set_interval(1,12000,15000,"turn-1")
        with self.assertRaises(ValueError):
            self.preview()

    def test_unknown_scope_and_gap_refused(self):
        self.data["scope_disjoint_confirmed"]=False
        self.write()
        with self.assertRaises(ValueError):
            self.preview()
        self.set_interval(0,10000,12000,"turn-1")
        self.data["telemetry"]["events"][0]["params"]["tokenUsage"]["last"]=self.counts(1000)
        self.write()
        with self.assertRaises(ValueError):
            self.preview()

    def test_wrong_turn_and_session_stop_refused(self):
        self.data["turn_ids"]=["wrong"]
        self.write()
        with self.assertRaises(ValueError):
            self.preview()
        self.set_interval(0,10000,12000,"turn-1")
        self.data["telemetry"]["session_stopped"]=True
        self.write()
        with self.assertRaises(ValueError):
            self.preview()

    def test_stale_preview_and_wrong_actor(self):
        p=self.preview()
        before=self.ledger.read_bytes()
        with self.assertRaises(ValueError):
            self.apply(p,actor="director")
        self.set_interval(0,10000,13000,"turn-1")
        with self.assertRaises(ValueError):
            self.apply(p)
        self.assertEqual(before,self.ledger.read_bytes())

    def test_legacy_whole_thread_collision_both_directions(self):
        original=copy.deepcopy(self.data)
        t=dict(self.data["telemetry"],session_stopped=True)
        self.source.write_text(json.dumps(t),encoding="utf-8")
        p=reconcile(self.vault,self.project,self.source)
        reconcile(self.vault,self.project,self.source,apply=True,actor="executive-producer",
                  approval_ref="legacy",confirm_sha256=p["preview_sha256"])
        self.set_interval(1,12000,15000,"turn-2")
        with self.assertRaises(ValueError):
            self.preview()
        save(self.ledger,self.rows)
        self.data=original
        self.write()
        self.apply()
        self.set_interval(1,12000,15000,"turn-2")
        t=dict(self.data["telemetry"],session_stopped=True)
        self.source.write_text(json.dumps(t),encoding="utf-8")
        with self.assertRaises(ValueError):
            reconcile(self.vault,self.project,self.source)

    def test_known_or_reserved_usage_refused(self):
        for changes in (dict(total_tokens=10),dict(status="reserved",settled=None)):
            save(self.ledger,[dict(self.rows[0],**changes),self.rows[1]])
            with self.assertRaises(ValueError):
                self.preview()

    def test_schema3_preserved_by_other_settlement(self):
        self.apply()
        _,rows=state(self.vault,self.project)
        new=dict(self.rows[1],status="reserved",settled=None)
        save(self.ledger,[rows[0],new])
        settle(self.vault,self.project,new["dispatch_id"],"abandoned",1000)
        self.assertEqual(json.loads(self.ledger.read_text())["schema_version"],3)
        self.assertEqual(state(self.vault,self.project)[1][0],rows[0])

    def test_tampered_interval_fails_validation(self):
        self.apply()
        raw=json.loads(self.ledger.read_text())
        raw["attempts"][0]["reconciliation"]["interval"]["final"]["total_tokens"]+=1
        self.ledger.write_text(json.dumps(raw),encoding="utf-8")
        with self.assertRaises(ValueError):
            state(self.vault,self.project)
