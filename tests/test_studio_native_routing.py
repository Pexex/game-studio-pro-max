"""Offline regression coverage. All model names and native responses are fixtures."""
import io
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from tools.studio_intelligence import recommend, ROOT
from tools.studio_model_registry import select
from tools.studio_native_catalog import snapshot, resolve, codex_pairs, discover_codex
from tools.studio_dispatch import prepare, inspect_result, USAGE_KEYS
from tools.studio_tasks import create, transition, read, task_path
from tools.studio_mcp import Hub


def pair(model="fixture-fast", effort="low", tier=2, cost=1, **flags):
    return dict(model=model, effort=effort, tier=tier, effort_rank=1,
                cost_rank=cost, available=True, authorized=True, included=True) | flags


def policy(*pairs, host="codex"):
    return {"host": host, "pairs": list(pairs)}


def observed(*pairs, host="codex", now=None):
    return snapshot(host, "operator-picker",
                    [{k: p[k] for k in ("model", "effort")} for p in pairs], now)


def route(**kwargs):
    return recommend(**(dict(role="gameplay-programmer", host="codex",
                             operation="implement", complexity="standard", risk="low") | kwargs))


class IntelligenceTests(unittest.TestCase):
    def test_all_roles_have_defaults(self):
        registry = json.loads((ROOT / "core/agents/registry.json").read_text(encoding="utf-8"))
        for role in registry["roles"]:
            self.assertIn(route(role=role["id"])["profile"], ("T2", "T3"))

    def test_complexity_risk_and_retry(self):
        self.assertEqual(route(complexity="routine")["profile"], "T1")
        self.assertEqual(route(complexity="routine", risk="critical")["profile"], "T4")
        self.assertEqual(route(uncertain=True)["profile"], "T3")
        self.assertEqual(route(cross_domain=True)["profile"], "T3")
        self.assertEqual(route(failures=1)["profile"], "T3")
        self.assertEqual(route(failures=2)["action"], "stop-and-escalate")
        self.assertEqual(route(operation="deterministic")["profile"], "T0")
        self.assertTrue(route(risk="high")["independent_review_required"])

    def test_invalid_inputs(self):
        for kwargs in ({"role": "missing"}, {"host": "other"}, {"failures": True},
                       {"failures": 4}, {"uncertain": 1}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                route(**kwargs)

    def test_joint_pair_selection(self):
        rows = [pair("small", "high", tier=2, cost=8),
                pair("strong", "low", tier=3, cost=3),
                pair("weak", tier=1, cost=1)]
        result = select(route(), json.dumps(policy(*rows)))
        self.assertEqual((result["model"], result["native_effort"]), ("strong", "low"))
        self.assertEqual(result["authorization"], "none")

    def test_excluded_pairs_and_no_downgrade(self):
        rows = [pair("paid", included=False), pair("unapproved", authorized=False),
                pair("hidden", available=False), pair("weak", tier=1)]
        result = select(route(), json.dumps(policy(*rows)))
        self.assertIsNone(result["model"])
        self.assertEqual(result["action"], "stop-and-request-capability")

    def test_bad_inventory(self):
        for inv in (policy(pair(), host="claude"), policy(pair(), pair()),
                    policy(pair(tier=True)), policy(pair(included=1))):
            with self.subTest(inv=inv), self.assertRaises(ValueError):
                select(route(), json.dumps(inv))

    def test_catalog_intersection_and_expiry(self):
        fast, strong = pair(), pair("fixture-strong", tier=3, cost=4)
        cat = observed(strong, now=100)
        result = resolve(route(), cat, policy(fast, strong), now=101)
        self.assertEqual(result["model"], strong["model"])
        self.assertEqual(result["catalog_pair_count"], 1)
        self.assertEqual(len(result["catalog_sha256"]), 64)
        for now in (99, 3701):
            self.assertEqual(resolve(route(), cat, policy(strong), now=now)["model_selection"],
                             "refresh-native-catalog")
        self.assertEqual(resolve(route(), cat, policy(fast), now=101)["model_selection"],
                         "no-observed-policy-pair")

    def test_hidden_and_invalid_native_metadata(self):
        row = {"model": "fixture", "supportedReasoningEfforts": [{"reasoningEffort": "medium"}]}
        self.assertEqual(codex_pairs([row, dict(row, hidden=True)]),
                         [{"model": "fixture", "effort": "medium"}])
        with self.assertRaises(ValueError):
            codex_pairs([dict(row, hidden="false")])

    def test_mocked_discovery_pagination(self):
        def reply(i, data, cursor):
            return {"id": i, "result": {"data": data, "nextCursor": cursor}}
        def model(name):
            return {"model": name, "supportedReasoningEfforts": [{"reasoningEffort": "low"}]}
        messages = [{"id": 0, "result": {}},
                    reply(1, [model("fixture-a")], "page2"),
                    reply(2, [model("fixture-b")], None)]
        proc = Mock()
        proc.stdin = Mock()
        proc.stdout = io.BytesIO(b"".join(json.dumps(m).encode() + b"\n" for m in messages))
        proc.poll.return_value = None
        with patch("tools.studio_native_catalog.shutil.which", return_value="/fixture/codex"), \
             patch("tools.studio_native_catalog.subprocess.Popen", return_value=proc) as spawn:
            cat = discover_codex()
        self.assertEqual(len(cat["pairs"]), 2)
        spawn.assert_called_once()
        sent = [json.loads(c.args[0]) for c in proc.stdin.write.call_args_list]
        self.assertEqual([m["method"] for m in sent],
                         ["initialize", "initialized", "model/list", "model/list"])
        self.assertEqual(sent[-1]["params"]["cursor"], "page2")
        proc.kill.assert_called_once()


class DispatchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.vault = Path(temp.name)
        self.project = "fixture"
        self.plan = dict(task="Implement bounded fixture", acceptance="Evidence of behavior",
                         owner="gameplay-programmer", reviewer="qa-engineer",
                         status="proposed", cost_policy="free-only", approval_required=True,
                         context_paths=["core/agents/gameplay-programmer.md",
                                        "core/agents/qa-engineer.md",
                                        ".agents/skills/game-feel/SKILL.md"],
                         write_paths=["src/player.gd"])
        self.task = create(self.vault, self.project, self.plan)["id"]
        self.path = task_path(self.vault, self.project, self.task)
        self.project_root = self.path.parent.parent
        (self.project_root / "state.md").write_text("Fixture state", encoding="utf-8")
        self.pair = pair(tier=4)
        self.cat = observed(self.pair)
        self.policy = policy(self.pair)

    def start(self):
        transition(self.vault, self.project, self.task, "approve", "executive-producer", "fixture approval")
        transition(self.vault, self.project, self.task, "start", "gameplay-programmer", "fixture start")

    def prepare(self, **kwargs):
        args = dict(host="codex", complexity="standard", risk="low",
                    required_notes=["state.md"], catalog=self.cat, policy=self.policy)
        return prepare(self.vault, self.project, self.task, **(args | kwargs))

    def result(self, packet, **kwargs):
        return dict(dispatch_id=packet["dispatch_id"], status="completed",
                    summary="Fixture implementation", files=["src/player.gd"],
                    evidence=["Fixture evidence"], decisions=[], blockers=[],
                    next_step="Independent review", actual_model=self.pair["model"],
                    actual_effort=self.pair["effort"],
                    usage={k: None for k in USAGE_KEYS}) | kwargs

    def inspect(self, packet, result):
        return inspect_result(self.vault, self.project, self.task, packet, result)

    def test_requires_started_task(self):
        with self.assertRaises(ValueError):
            self.prepare()

    def test_owner_packet_is_read_only_and_scoped(self):
        self.start()
        before = self.path.read_bytes()
        packet = self.prepare()
        self.assertEqual(packet["status"], "awaiting-native-confirmation")
        self.assertEqual(packet["contract"]["write_paths"], ["src/player.gd"])
        self.assertFalse(packet["native_preview"]["applied"])
        self.assertIn("Fixture state", packet["context"]["context"])
        self.assertNotIn("studio:core/agents/qa-engineer.md",
                         [m["key"] for m in packet["context"]["manifest"]])
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.prepare()["dispatch_id"], packet["dispatch_id"])

    def test_review_separate_role_and_no_writes(self):
        self.start()
        transition(self.vault, self.project, self.task, "submit", "gameplay-programmer", "fixture evidence")
        packet = self.prepare(phase="review")
        self.assertEqual(packet["contract"]["role"], "qa-engineer")
        self.assertEqual(packet["contract"]["write_paths"], [])
        self.assertNotIn("studio:core/agents/gameplay-programmer.md",
                         [m["key"] for m in packet["context"]["manifest"]])

    def test_missing_policy_and_retry_stop(self):
        self.start()
        self.assertEqual(self.prepare(policy=None)["reason"], "operator-native-policy-required")
        self.assertEqual(self.prepare(failures=2)["reason"], "stop-and-escalate")

    def test_required_context_cannot_escape_or_overflow(self):
        self.start()
        for name in ("../outside.md", "Tasks/" + self.task + ".md", ".hidden.md"):
            with self.subTest(name=name), self.assertRaises((ValueError, OSError)):
                self.prepare(required_notes=[name])
        (self.project_root / "large.md").write_text("x"*20000, encoding="utf-8")
        with self.assertRaises(ValueError):
            self.prepare(required_notes=["large.md"])

    def test_result_claims_and_stale_task(self):
        self.start()
        packet = self.prepare()
        result = self.result(packet)
        self.assertEqual(self.inspect(packet, result)["status"], "candidate-for-human-review")
        bad = self.result(packet, actual_model="different", files=["outside.gd"], evidence=[])
        self.assertEqual(set(self.inspect(packet, bad)["issues"]),
                         {"native-settings-mismatch", "reported-file-scope-mismatch", "completion-evidence-inadequate"})
        self.assertIsNone(self.inspect(packet, result)["task_transition"])
        transition(self.vault, self.project, self.task, "submit", "gameplay-programmer", "fixture evidence")
        with self.assertRaises(ValueError):
            self.inspect(packet, result)

    def test_mcp_bound_policy_and_dispatch(self):
        self.start()
        cat, pol = self.vault / "catalog.json", self.vault / "policy.json"
        cat.write_text(json.dumps(self.cat), encoding="utf-8")
        pol.write_text(json.dumps(self.policy), encoding="utf-8")
        hub = Hub(self.vault, self.project, native_catalog=cat, native_policy=pol)
        args = dict(task_id=self.task, host="codex", complexity="standard", risk="low",
                    required_notes=["state.md"])
        self.assertEqual(hub.call("studio_dispatch", args)["contract"]["model"], self.pair["model"])
        with self.assertRaises(ValueError):
            hub.call("studio_intelligence", dict(role="gameplay-programmer", host="codex",
                     operation="implement", complexity="standard", risk="low",
                     inventory_json=json.dumps(self.policy)))
        with self.assertRaises(ValueError):
            Hub(self.vault, self.project).call("studio_dispatch", args)
