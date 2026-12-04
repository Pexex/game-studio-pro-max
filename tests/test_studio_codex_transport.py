import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

from tools.studio_budget import paths, save
from tools.studio_execution_controller import binding, Controller
from tools.studio_codex_transport import StdioChannel, TransportError, interrupt_preview, pump


class FakeClock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now


class FakeChannel:
    def __init__(self, clock, messages=(), fail=False):
        self.clock, self.messages, self.fail = clock, list(messages), fail
        self.sent = []

    def receive(self, timeout):
        self.clock.now += timeout
        return self.messages.pop(0) if self.messages else None

    def send(self, message, timeout):
        self.sent.append(message)
        if self.fail:
            raise TransportError("fixture")


class TransportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        (self.vault/"03-Projects"/"fixture").mkdir(parents=True)
        directory, policy, ledger, _ = paths(self.vault,"fixture")
        directory.mkdir()
        policy.write_text(json.dumps(dict(schema_version=1,project_tokens=10000,
            task_tokens=6000,role_tokens=6000,owner_attempt_tokens=4000,
            review_attempt_tokens=2000,project_review_reserve=2000,
            task_review_reserve=1000,max_attempts_per_phase=3)),encoding="utf-8")
        self.row=dict(dispatch_id="DSP-"+"a"*64,task_id="TASK-"+"a"*32,phase="owner",
                      role="gameplay-programmer",model="fixture",effort="low",
                      reserved_tokens=4000,status="reserved",total_tokens=None,created="fixture",settled=None)
        save(ledger,[self.row])
        self.ledger = ledger

    @staticmethod
    def counts(n):
        return dict(inputTokens=n,cachedInputTokens=n//2,outputTokens=0,reasoningOutputTokens=0,totalTokens=n)

    def controller(self):
        request=dict(schema_version=1,dispatch_id=self.row["dispatch_id"],thread_id="thread-1",
                     client_version="fixture",mode="direct",baseline=self.counts(10000),
                     limits=dict(max_tokens=3000,max_seconds=60,max_advances=4),
                     silence_seconds=2,scope_confirmed=True)
        b=binding(self.vault,"fixture",request)
        c=Controller(b,b["binding_sha256"])
        c.attach_turn("turn-1")
        return c

    def usage(self,last,total):
        return dict(method="thread/tokenUsage/updated",params=dict(threadId="thread-1",turnId="turn-1",
                    tokenUsage=dict(last=self.counts(last),total=self.counts(total))))

    def terminal(self,status="interrupted"):
        return dict(method="turn/completed",params=dict(threadId="thread-1",turn=dict(id="turn-1",status=status)))

    def run_pump(self,c,ch,clock,approved=True):
        sha=interrupt_preview(c,"interrupt-1")["sha256"] if approved else None
        return pump(c,ch,"interrupt-1",approved_interrupt_sha256=sha,clock=clock)

    def test_threshold_ack_terminal_late_usage(self):
        c=self.controller(); clock=FakeClock()
        ch=FakeChannel(clock,[self.usage(3000,13000),{"id":"interrupt-1","result":{}},
                              self.terminal(),self.usage(1000,14000)])
        before=self.ledger.read_bytes()
        result=self.run_pump(c,ch,clock)
        self.assertEqual(len(ch.sent),1)
        self.assertTrue(result["interrupt_flushed"])
        self.assertEqual(c.status()["terminal_status"],"interrupted")
        self.assertEqual(c.status()["observed_total_tokens"],4000)
        self.assertFalse(result["final_evidence_ready"])
        self.assertEqual(before,self.ledger.read_bytes())

    def test_silence_requires_approval(self):
        c=self.controller(); clock=FakeClock(); ch=FakeChannel(clock)
        result=self.run_pump(c,ch,clock,False)
        self.assertEqual(result["blocker"],"interrupt-approval-required")
        self.assertEqual(ch.sent,[])
        self.assertIsNone(c.monitor.usage)

    def test_silence_interrupt_without_terminal(self):
        c=self.controller(); clock=FakeClock(); ch=FakeChannel(clock)
        result=self.run_pump(c,ch,clock)
        self.assertEqual(result["blocker"],"terminal-not-observed")
        self.assertEqual(len(ch.sent),1)
        self.assertIsNone(c.terminal)

    def test_unknown_delivery_no_retry(self):
        c=self.controller(); clock=FakeClock(); ch=FakeChannel(clock,fail=True)
        result=self.run_pump(c,ch,clock)
        self.assertEqual(result["blocker"],"interrupt-delivery-unknown")
        self.assertEqual(len(ch.sent),1)
        self.assertTrue(c.integrity_failed)

    def test_server_approval_never_answered(self):
        c=self.controller(); clock=FakeClock()
        ch=FakeChannel(clock,[{"id":44,"method":"item/commandExecution/requestApproval","params":{}},
                             self.terminal()])
        self.run_pump(c,ch,clock)
        self.assertEqual([x["method"] for x in ch.sent],["turn/interrupt"])
        self.assertIn("server-request-needs-operator",c.reasons)
        self.assertTrue(c.integrity_failed)

    def test_wrong_approval_no_io(self):
        c=self.controller(); clock=FakeClock(); ch=FakeChannel(clock)
        with self.assertRaises(ValueError):
            pump(c,ch,"interrupt-1",approved_interrupt_sha256="0"*64,clock=clock)
        self.assertEqual(ch.sent,[])
        self.assertEqual(clock.now,0)

    def test_normal_completion_no_interrupt(self):
        c=self.controller(); clock=FakeClock()
        ch=FakeChannel(clock,[self.usage(1000,11000),self.terminal("completed")])
        result=self.run_pump(c,ch,clock)
        self.assertEqual(ch.sent,[])
        self.assertIsNone(result["blocker"])
        self.assertEqual(c.terminal,"completed")

    def test_duplicate_json_rejected(self):
        ch=StdioChannel(io.BytesIO(b'{"id":1,"id":2}\n'),io.BytesIO())
        try:
            with self.assertRaises(TransportError):
                ch.receive(2)
        finally:
            ch.release()
            self.assertTrue(ch.join())

    def test_stdio_restricts_outbound(self):
        out=io.BytesIO()
        ch=StdioChannel(io.BytesIO(),out)
        try:
            with self.assertRaises(TransportError):
                ch.send({"id":"x","method":"turn/start","params":{}})
            self.assertEqual(out.getvalue(),b"")
        finally:
            ch.release()
            self.assertTrue(ch.join())

    def test_real_pipes_to_synthetic_child(self):
        # Only the Python test fixture is started, never Codex or inference.
        code=("import sys,json\n"
              "print(json.dumps({'method':'fixture/ready','params':{}}),flush=True)\n"
              "r=json.loads(sys.stdin.readline())\n"
              "print(json.dumps({'id':r['id'],'result':{}}),flush=True)\n")
        proc=subprocess.Popen([sys.executable,"-u","-c",code],stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
        ch=StdioChannel(proc.stdout,proc.stdin)
        try:
            self.assertEqual(ch.receive(5)["method"],"fixture/ready")
            ch.send({"id":"fixture-1","method":"turn/interrupt",
                     "params":{"threadId":"thread-1","turnId":"turn-1"}})
            self.assertEqual(ch.receive(5),{"id":"fixture-1","result":{}})
            self.assertEqual(proc.wait(timeout=5),0)
        finally:
            ch.release()
            if proc.poll() is None:
                proc.kill()
            proc.wait(timeout=5)
            ch.join(2)
            proc.stdin.close()
            proc.stdout.close()
