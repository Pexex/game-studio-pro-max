import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_budget import paths, report, save, state, evaluate, settle
from tools.studio_policy_governance import change_policy, inspect_policy


class GovernanceTests(unittest.TestCase):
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
                        phase="owner", role="gameplay-programmer", model="fixture", effort="low",
                        reserved_tokens=4000, status="completed", total_tokens=8000,
                        created="fixture", settled="fixture")
        save(self.ledger, [self.row])
        self.proposal = self.vault / "proposal.json"
        self.propose()

    def propose(self, **changes):
        self.proposal.write_text(json.dumps(self.policy | changes), encoding="utf-8")

    def preview(self, reason="fixture reason"):
        return change_policy(self.vault, self.project, self.proposal, reason=reason)

    def apply(self, p, ref="approval-1", **kwargs):
        args = dict(reason=p["reason"], apply=True, actor="executive-producer",
                    confirm_sha256=p["preview_sha256"], approval_ref=ref) | kwargs
        return change_policy(self.vault, self.project, self.proposal, **args)

    def adopt(self):
        return self.apply(self.preview())

    def test_adoption_preserves_values_and_ledger(self):
        before = self.policy_file.read_bytes(), self.ledger.read_bytes()
        p = self.preview()
        self.assertEqual(p["kind"], "adopt")
        self.assertEqual(p["changes"], {})
        self.assertEqual(before, (self.policy_file.read_bytes(), self.ledger.read_bytes()))
        self.assertEqual(report(self.vault, self.project)["policy_governance"]["status"], "legacy-unverified")
        self.apply(p)
        self.assertEqual(state(self.vault, self.project)[0], self.policy)
        self.assertEqual(self.ledger.read_bytes(), before[1])
        self.assertEqual(inspect_policy(self.vault, self.project)["status"], "governed")

    def test_adopt_before_change(self):
        self.propose(project_tokens=20000)
        with self.assertRaises(ValueError):
            self.preview()

    def test_approved_change_and_review_reduction(self):
        self.adopt()
        before = self.ledger.read_bytes()
        self.propose(project_tokens=20000, project_review_reserve=1000)
        p = self.preview("Explicit review reserve proposal")
        self.assertTrue(p["review_protection_reduced"])
        self.assertEqual(p["remaining_after"], 12000)
        self.apply(p, "approval-2")
        policy, rows = state(self.vault, self.project)
        self.assertEqual(policy["project_tokens"], 20000)
        self.assertEqual(policy["project_review_reserve"], 1000)
        self.assertEqual(self.ledger.read_bytes(), before)
        history = inspect_policy(self.vault, self.project)["history"]
        self.assertEqual(len(history), 2)
        self.assertEqual(history[1]["before"], self.policy)
        self.assertEqual(history[1]["previous_record_sha256"], history[0]["record_sha256"])
        decision = evaluate(policy, rows, "TASK-"+"b"*32, "owner", "another-role", True)
        self.assertEqual(decision["status"], "candidate")

    def test_bad_approval_and_duplicate_reference(self):
        p = self.preview()
        before = self.policy_file.read_bytes()
        for kwargs in (dict(actor="studio-director"), dict(confirm_sha256="0"*64), dict(reason="changed")):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.apply(p, **kwargs)
        self.assertEqual(before, self.policy_file.read_bytes())
        self.apply(p)
        self.propose(project_tokens=20000)
        with self.assertRaises(ValueError):
            self.apply(self.preview())

    def test_stale_ledger_and_policy(self):
        p = self.preview()
        save(self.ledger, [dict(self.row, total_tokens=9000)])
        with self.assertRaises(ValueError):
            self.apply(p)
        p = self.preview()
        self.policy_file.write_text(json.dumps(self.policy | {"project_tokens": 15000}), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.apply(p)

    def test_active_and_lock_refuse(self):
        p = self.preview()
        save(self.ledger, [dict(self.row, status="reserved", total_tokens=None, settled=None)])
        with self.assertRaises(ValueError):
            self.preview()
        save(self.ledger, [self.row])
        self.lock.touch()
        with self.assertRaises(OSError):
            self.apply(p)

    def test_direct_active_edit_refused(self):
        self.adopt()
        document = json.loads(self.policy_file.read_text(encoding="utf-8"))
        document["active"]["project_review_reserve"] = 0
        self.policy_file.write_text(json.dumps(document), encoding="utf-8")
        with self.assertRaises(ValueError):
            state(self.vault, self.project)

    def test_history_edit_refused(self):
        self.adopt()
        document = json.loads(self.policy_file.read_text(encoding="utf-8"))
        document["history"][0]["reason"] = "edited"
        self.policy_file.write_text(json.dumps(document), encoding="utf-8")
        with self.assertRaises(ValueError):
            report(self.vault, self.project)

    def test_governed_policy_compatible_with_settlement(self):
        self.adopt()
        before = self.policy_file.read_bytes()
        reserved = dict(self.row, status="reserved", settled=None, total_tokens=None)
        save(self.ledger, [reserved])
        settle(self.vault, self.project, self.row["dispatch_id"], "completed", 1234)
        self.assertEqual(report(self.vault, self.project)["totals"]["accounted_tokens"], 1234)
        self.assertEqual(self.policy_file.read_bytes(), before)

    def test_invalid_and_noop_proposals(self):
        self.adopt()
        with self.assertRaises(ValueError):
            self.preview()
        self.propose(project_tokens=-1)
        with self.assertRaises(ValueError):
            self.preview()
        self.proposal.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
        with self.assertRaises(ValueError):
            self.preview()
