import json
from pathlib import Path
import tempfile
import unittest

from tools.studio_budget import paths, save
from tools.studio_delegation import advise
from tools.studio_tasks import create, task_path


class DelegationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.project = "fixture"
        self.task = self.create()
        directory, self.policy_path, self.ledger, _ = paths(self.vault, self.project)
        directory.mkdir()
        self.policy = dict(schema_version=1, project_tokens=20000, task_tokens=10000,
                           role_tokens=10000, owner_attempt_tokens=4000, review_attempt_tokens=2000,
                           project_review_reserve=2000, task_review_reserve=2000, max_attempts_per_phase=3)
        self.policy_path.write_text(json.dumps(self.policy), encoding="utf-8")
        self.request = dict(schema_version=1, host="codex", operation="implement", complexity="routine",
                            risk="low", cross_domain=False, uncertain=False, material=False,
                            specialty_needed=False, t0_covers_task=False, t0_operation=None,
                            reviewer_available=False, options={"direct":self.option(1000),
                            "delegated":self.option(2000, 500)})

    def create(self, reviewer=None):
        return create(self.vault,self.project,dict(task="Fixture",acceptance="Evidence",
            owner="gameplay-programmer",reviewer=reviewer,status="proposed",cost_policy="free-only",
            approval_required=True,context_paths=["core/agents/gameplay-programmer.md"]))["id"]

    @staticmethod
    def option(owner, coordination=0, review=0):
        return dict(owner_tokens=owner, coordination_tokens=coordination, review_tokens=review,
                    capability_confirmed=True,scope_confirmed=True,basis_sha256="a"*64)

    def decision(self):
        return advise(self.vault,self.project,self.task,self.request)["decision"]

    def test_direct_without_mutation(self):
        before=task_path(self.vault,self.project,self.task).read_bytes()
        d=self.decision()
        self.assertEqual(d["selected_mode"],"direct")
        self.assertEqual(d["authorization"],"none")
        self.assertFalse(self.ledger.exists())
        self.assertEqual(before,task_path(self.vault,self.project,self.task).read_bytes())

    def test_virtual_specialty_without_new_owner_session(self):
        self.request["specialty_needed"]=True
        self.request["options"]["virtual-specialist"]=self.option(1500)
        self.assertEqual(self.decision()["selected_mode"],"virtual-specialist")

    def test_delegation_requires_scope_and_capability(self):
        self.request["options"]["direct"]["capability_confirmed"]=False
        self.assertEqual(self.decision()["selected_mode"],"delegated")
        self.request["options"]["delegated"]["scope_confirmed"]=False
        self.assertIsNone(self.decision()["selected_mode"])

    def test_studio_requires_cross_domain(self):
        self.request["options"]={"studio":self.option(1000,100)}
        self.assertIsNone(self.decision()["selected_mode"])
        self.request["cross_domain"]=True
        self.assertEqual(self.decision()["selected_mode"],"studio")

    def test_mandatory_review_cannot_be_removed(self):
        self.request["risk"]="high"
        self.assertIn("independent-reviewer-not-declared",self.decision()["blockers"])
        self.task=self.create("qa-engineer")
        self.request["reviewer_available"]=True
        self.assertIsNone(self.decision()["selected_mode"])
        self.request["options"]={"direct":self.option(1000,0,1200)}
        self.assertEqual(self.decision()["selected_mode"],"direct")
        self.assertTrue(self.decision()["independent_review_required"])

    def test_combined_budget_and_estimate_limits(self):
        self.task=self.create("qa-engineer")
        self.request["reviewer_available"]=True
        self.request["options"]={"direct":self.option(3500,1000,1000)}
        self.assertIsNone(self.decision()["selected_mode"])
        self.request["options"]={"direct":self.option(1000,100,1000)}
        self.policy.update(task_tokens=5000,task_review_reserve=0)
        self.policy_path.write_text(json.dumps(self.policy),encoding="utf-8")
        self.assertIsNone(self.decision()["selected_mode"])

    def test_missing_budget_blocks_even_direct(self):
        self.policy_path.unlink()
        self.policy_path.parent.rmdir()
        self.assertIn("owner-budget-unavailable",self.decision()["blockers"])

    def test_unknown_estimate_not_zero(self):
        self.request["options"]={"direct":self.option(None)}
        d=self.decision()
        self.assertIsNone(d["selected_mode"])
        self.assertIn("estimate-incomplete",d["options"][0]["reasons"])

    def test_t0_known_read_only_operation(self):
        self.request.update(operation="deterministic",t0_operation="verify-files",t0_covers_task=True)
        self.assertEqual(self.decision()["selected_mode"],"t0")
        self.request["t0_covers_task"]=False
        self.assertIsNone(self.decision()["selected_mode"])
        self.request["t0_operation"]="shell"
        with self.assertRaises(ValueError):
            self.decision()

    def test_prior_failures_stop_instead_of_mode_switch(self):
        rows=[dict(dispatch_id="DSP-"+str(i)*64,task_id=self.task,phase="owner",
                   role="gameplay-programmer",model="fixture",effort="low",
                   reserved_tokens=4000,status="failed",total_tokens=1000,
                   created="fixture",settled="fixture") for i in (1,2)]
        save(self.ledger,rows)
        self.assertIn("stop-and-review-prior-failures",self.decision()["blockers"])

    def test_boolean_token_count_rejected(self):
        self.request["options"]["direct"]["owner_tokens"]=True
        with self.assertRaises(ValueError):
            self.decision()
