import copy
import unittest

from tools.studio_benchmark import CASE_IDS, get_case, metadata, score, specification
from tools.studio_calibration import plan


class PublicBenchmarkTests(unittest.TestCase):
    def solutions(self):
        return {
            "inventory-transaction":dict(guards=["positive","stock","capacity"],
                mutation_order="validate-first",reject_mutates=False,amount_mode="exact"),
            "reward-regression":dict(defects=["non-atomic-reward-marker","invalid-event-paid"],
                fix_order=["validate","check-processed-id","stage-reward-and-marker","commit"],atomic_commit=True),
            "economy-balance":dict(prices=[10,15,20]),
            "save-contract-doc":dict(entries=[dict(operation=e["id"],status=e["status"],
                mutates=e["persisted_change"],detail=e["detail"]) for e in get_case("save-contract-doc")["input"]["cases"]]),
            "quest-graph-review":dict(missing=[["herbalist","unknown"]],cycles=[["tower","bridge"],["loop"]],
                blocked=["tower","bridge","finale","herbalist","village","loop"])
        }

    def test_all_reference_solutions(self):
        for cid,answer in self.solutions().items():
            with self.subTest(case=cid):
                result=score(cid,answer)
                self.assertTrue(result["accepted"],result)
                self.assertEqual(set(result["criteria"]),set(metadata(get_case(cid))["criteria"]))

    def test_bad_answers_not_accepted(self):
        answers=self.solutions()
        answers["inventory-transaction"]["guards"]=["stock"]
        answers["reward-regression"]["atomic_commit"]=False
        answers["economy-balance"]["prices"]=[12,19,27]
        answers["save-contract-doc"]["entries"][0]["mutates"]=True
        answers["quest-graph-review"]["blocked"].append("start")
        for cid,answer in answers.items():
            with self.subTest(case=cid):
                self.assertFalse(score(cid,answer)["accepted"])

    def test_multiple_valid_designs(self):
        self.assertTrue(score("economy-balance",{"prices":[9,15,21]})["accepted"])
        self.assertFalse(score("economy-balance",{"prices":[12,17,19]})["accepted"])

    def test_duplicate_doc_and_graph_rows_not_accepted(self):
        a=self.solutions()
        a["save-contract-doc"]["entries"].append(a["save-contract-doc"]["entries"][0])
        a["quest-graph-review"]["cycles"].append(["bridge","tower"])
        for cid in ("save-contract-doc","quest-graph-review"):
            self.assertFalse(score(cid,a[cid])["accepted"])

    def test_reject_unstructured_and_bool_as_integer(self):
        for cid in CASE_IDS:
            with self.subTest(case=cid),self.assertRaises(ValueError):
                score(cid,{"code":"print('never run')"})
        with self.assertRaises(ValueError):
            score("economy-balance",{"prices":[True,15,20]})

    def test_stable_spec_and_matched_plan(self):
        spec=specification("codex","fixture","observed-model","medium",{"commit":"fixture"})
        self.assertEqual(spec["axis"],"strategy")
        self.assertEqual(len(spec["cases"]),5)
        self.assertEqual(len({c["fixture_sha256"] for c in spec["cases"]}),5)
        self.assertEqual(len(plan(spec)["plan"]["trials"]),10)
        self.assertEqual(spec,specification("codex","fixture","observed-model","medium",{"commit":"fixture"}))

    def test_controls_change_plan(self):
        a=specification("codex","fixture","observed-model","medium",{"commit":"a"})
        b=specification("codex","fixture","observed-model","medium",{"commit":"b"})
        self.assertNotEqual(plan(a)["plan_sha256"],plan(b)["plan_sha256"])
