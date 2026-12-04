import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_budget import paths, save
from tools.studio_execution_controller import binding, Controller, replay


class ControllerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        (self.vault/"03-Projects"/self.project).mkdir(parents=True)
        directory, policy, self.ledger, _ = paths(self.vault,self.project)
        directory.mkdir()
        policy.write_text(json.dumps(dict(schema_version=1,project_tokens=10000,
            task_tokens=6000,role_tokens=6000,owner_attempt_tokens=4000,
            review_attempt_tokens=2000,project_review_reserve=2000,
            task_review_reserve=1000,max_attempts_per_phase=3)),encoding="utf-8")
        self.row=dict(dispatch_id="DSP-"+"a"*64,task_id="TASK-"+"a"*32,phase="owner",
                      role="gameplay-programmer",model="fixture",effort="low",
                      reserved_tokens=4000,status="reserved",total_tokens=None,created="fixture",settled=None)
        save(self.ledger,[self.row])
        self.request=dict(schema_version=1,dispatch_id=self.row["dispatch_id"],thread_id="thread-1",
                          client_version="fixture",mode="direct",baseline=self.counts(10000),
                          limits=dict(max_tokens=3000,max_seconds=60,max_advances=4),
                          silence_seconds=10,scope_confirmed=True)

    @staticmethod
    def counts(n):
        return dict(inputTokens=n,cachedInputTokens=n//2,outputTokens=0,reasoningOutputTokens=0,totalTokens=n)

    def bind(self):
        return binding(self.vault,self.project,self.request)

    def controller(self):
        b=self.bind()
        c=Controller(b,b["binding_sha256"])
        c.attach_turn("turn-1")
        return c

    def usage(self,last,total,turn="turn-1"):
        return dict(method="thread/tokenUsage/updated",params=dict(threadId="thread-1",turnId=turn,
                    tokenUsage=dict(last=self.counts(last),total=self.counts(total))))

    def terminal(self,status="completed"):
        return dict(method="turn/completed",params=dict(threadId="thread-1",turn=dict(id="turn-1",status=status)))

    def finish(self,c,total=12000,stopped=False):
        return c.finish(self.counts(total),final_scope_confirmed=True,
                        no_active_work_confirmed=True,session_stopped_confirmed=stopped)

    def test_binding_reservation_and_digest(self):
        b=self.bind()
        with self.assertRaises(ValueError):
            Controller(b,"0"*64)
        self.request["limits"]["max_tokens"]=5000
        with self.assertRaises(ValueError):
            self.bind()

    def test_reused_turn_evidence_and_unchanged_ledger(self):
        before=self.ledger.read_bytes()
        c=self.controller()
        c.feed(self.usage(2000,12000),1)
        c.feed(self.terminal(),2)
        result=self.finish(c)
        self.assertEqual(result["usage"]["total_tokens"],2000)
        self.assertEqual(result["evidence"]["turn_ids"],["turn-1"])
        self.assertFalse(result["evidence"]["telemetry"]["session_stopped"])
        self.assertEqual(before,self.ledger.read_bytes())

    def test_interrupt_once_ack_not_terminal_overshoot(self):
        c=self.controller()
        c.feed(self.usage(3000,13000),1)
        req=c.next_interrupt("request-1")
        self.assertEqual(req["method"],"turn/interrupt")
        self.assertIsNone(c.next_interrupt("request-2"))
        c.receive_interrupt_response({"id":"request-1","result":{}})
        with self.assertRaises(ValueError):
            self.finish(c,13000)
        c.feed(self.usage(1000,14000),2)
        c.feed(self.terminal("interrupted"),3)
        result=self.finish(c,14000)
        self.assertEqual(result["outcome_candidate"],"abandoned")
        self.assertEqual(result["usage"]["total_tokens"],4000)

    def test_silence_before_first_event_and_duplicates(self):
        c=self.controller()
        self.assertIn("telemetry-silence",c.tick(10)["reasons"])
        c=self.controller()
        event=self.usage(1000,11000)
        c.feed(event,1)
        c.feed(event,9)
        self.assertIn("telemetry-silence",c.tick(11)["reasons"])

    def test_foreign_event_never_finishes(self):
        c=self.controller()
        c.feed(self.usage(1000,11000,"other-turn"),1)
        c.feed(self.terminal(),2)
        self.assertTrue(c.status()["integrity_failed"])
        with self.assertRaises(ValueError):
            self.finish(c,11000)

    def test_gap_and_wrong_final_counts_refused(self):
        c=self.controller()
        c.feed(self.usage(1000,12000),1)
        c.feed(self.terminal(),2)
        with self.assertRaises(ValueError):
            self.finish(c)
        c=self.controller()
        c.feed(self.usage(1000,11000),1)
        c.feed(self.terminal(),2)
        with self.assertRaises(ValueError):
            self.finish(c,12000)

    def test_dedicated_requires_session_stop(self):
        self.request["mode"]="dedicated"
        c=self.controller()
        c.feed(self.usage(2000,12000),1)
        c.feed(self.terminal(),2)
        with self.assertRaises(ValueError):
            self.finish(c)
        self.assertTrue(self.finish(c,stopped=True)["evidence"]["session_stopped"])

    def test_failed_ack_not_retried(self):
        c=self.controller()
        c.tick(10)
        c.next_interrupt("request-1")
        c.receive_interrupt_response({"id":"request-1","error":{"code":-1}})
        self.assertEqual(c.status()["interrupt_response"],"failed")
        self.assertIsNone(c.next_interrupt("request-2"))
        self.assertIsNone(c.status()["terminal_status"])

    def test_late_usage_after_terminal_is_preserved(self):
        c=self.controller()
        c.feed(self.usage(1000,11000),1)
        c.feed(self.terminal(),2)
        c.feed(self.usage(1000,12000),3)
        self.assertEqual(self.finish(c)["usage"]["total_tokens"],2000)

    def test_replay_never_transmits(self):
        b=self.bind()
        result=replay(b,b["binding_sha256"],dict(turn_id="turn-1",
            steps=[dict(kind="tick",elapsed=10)],final=None))
        self.assertEqual(result["native_requests_sent"],0)
        self.assertEqual(len(result["prepared_requests"]),1)
        self.assertEqual(result["status"]["status"],"stop-required")
