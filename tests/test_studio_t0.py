import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.studio_t0 import execute, verify_files, load_object, summarize_wave
from tools.studio_checkpoint import digest
from tools.studio_tasks import create


class T0Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root / "evidence.txt"
        self.file.write_bytes(b"fixture")
        self.sha = hashlib.sha256(b"fixture").hexdigest()

    def test_verify_and_mismatch_without_returning_contents(self):
        for sha, expected in ((self.sha, True), ("0"*64, False)):
            r = verify_files(self.root, [{"path": "evidence.txt", "sha256": sha}])
            self.assertEqual(r["all_match"], expected)
            self.assertNotIn("fixture", json.dumps(r))

    def test_invalid_paths_and_duplicates(self):
        for name in ("../evidence.txt", "/evidence.txt", "C:/evidence.txt",
                     "evidence.txt:stream", ".git/config", "a\\b", "a//b", "a/./b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                verify_files(self.root, [{"path": name, "sha256": self.sha}])
        row = {"path": "evidence.txt", "sha256": self.sha}
        with self.assertRaises(ValueError):
            verify_files(self.root, [row, row])

    def test_symlink_refused(self):
        alias = self.root / "alias.txt"
        try:
            alias.symlink_to(self.file)
        except OSError:
            self.skipTest("symlinks unavailable")
        with self.assertRaises(ValueError):
            verify_files(self.root, [{"path": "alias.txt", "sha256": self.sha}])

    def test_input_bounds_and_duplicate_json_keys(self):
        path = self.root / "input.json"
        for raw in (b'{"a":1,"a":2}', b"x"*(1024*1024+1)):
            path.write_bytes(raw)
            with self.assertRaises(ValueError):
                load_object(path)

    def test_unknown_operation_refused(self):
        with self.assertRaises(ValueError):
            execute("shell")

    def test_budget_summary_omits_role_details(self):
        (self.root/"03-Projects"/"fixture").mkdir(parents=True)
        result = execute("budget-summary", vault=self.root, project="fixture")
        self.assertEqual(result["profile"], "T0")
        self.assertFalse(result["inference_invoked"])
        self.assertFalse(result["result"]["enabled"])
        self.assertNotIn("by_role", result["result"])

    def test_task_summary_no_task_prose(self):
        plan = dict(task="PRIVATE TASK", acceptance="Evidence", owner="gameplay-programmer",
                    reviewer="qa-engineer", status="proposed", cost_policy="free-only",
                    approval_required=True, context_paths=["core/agents/gameplay-programmer.md",
                    "core/agents/qa-engineer.md"])
        record = create(self.root, "fixture", plan)
        result = execute("task-summary", vault=self.root, project="fixture", task_id=record["id"])
        self.assertEqual(result["result"]["task_id"], record["id"])
        self.assertNotIn("PRIVATE TASK", json.dumps(result))

    def test_wave_summary_no_context_and_digest_checks(self):
        context = {"context": "PRIVATE CONTEXT"}
        contract = dict(project="fixture", task_id="TASK-"+"a"*32, phase="owner",
                        role="gameplay-programmer", host="codex", profile="T2",
                        model="fixture", effort="medium", context_chars=15,
                        write_paths=[], parallel_scope=None, context_sha256=digest(context))
        packet = dict(contract=contract, dispatch_id="DSP-"+digest(contract), context=context)
        wave = dict(project="fixture", schema_version=1, packets=[packet], reservation_tokens=100)
        bundle = dict(status="awaiting-producer-confirmation", wave_sha256=digest(wave),
                      wave=wave, authorization="none")
        result = summarize_wave(bundle, "fixture")
        self.assertNotIn("PRIVATE CONTEXT", json.dumps(result))
        context["context"] = "changed"
        bundle["wave_sha256"] = digest(wave)
        with self.assertRaises(ValueError):
            summarize_wave(bundle, "fixture")

    def test_output_limit_refuses_without_truncation(self):
        with patch("tools.studio_t0.report", return_value=dict(
                enabled=True, policy={}, policy_governance={}, totals={"large":"x"*33000})):
            with self.assertRaises(ValueError):
                execute("budget-summary", vault=self.root, project="fixture")
