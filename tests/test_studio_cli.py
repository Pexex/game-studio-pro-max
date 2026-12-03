import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools.studio import COMMANDS, main

ROOT = Path(__file__).resolve().parents[1]


class StudioCLITests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "tools.studio", *args], cwd=ROOT,
                              capture_output=True, text=True, timeout=20)

    def test_help_all_commands_without_execution(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in COMMANDS:
            with self.subTest(command=command):
                self.assertIn(command, result.stdout)
                child = self.run_cli(command, "--help")
                self.assertEqual(child.returncode, 0, child.stderr)
                self.assertIn("usage:", child.stdout.lower())

    def test_unknown_command_does_not_import(self):
        with patch("tools.studio.importlib.import_module") as load, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["os"]), 2)
            load.assert_not_called()

    def test_forwards_arguments_and_restores_argv(self):
        old = sys.argv
        with patch("tools.studio.importlib.import_module") as load:
            def fake():
                self.assertEqual(sys.argv[1:], ["install", "--target", "a game"])
                raise SystemExit(2)
            load.return_value.main.side_effect = fake
            with self.assertRaises(SystemExit):
                main(["install", "--target", "a game"])
            self.assertIs(sys.argv, old)
            load.assert_called_once_with("tools.studio_setup")

    def test_install_preview_and_confirmed_apply_through_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            target, vault = Path(tmp) / "game space", Path(tmp) / "private vault"
            target.mkdir()
            vault.mkdir()
            args = ["install", "--target", str(target), "--vault", str(vault),
                    "--project", "fixture", "--host", "codex"]
            preview = self.run_cli(*args)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            data = json.loads(preview.stdout)
            self.assertFalse(list(target.iterdir()))
            applied = self.run_cli(*args, "--apply", "--confirm-sha256", data["preview_sha256"])
            self.assertEqual(applied.returncode, 0, applied.stderr)
            self.assertTrue((target / "STUDIO_START.md").exists())
            self.assertTrue((vault / "03-Projects/fixture/State.md").exists())
            diagnosed = self.run_cli("doctor", "--target", str(target), "--vault", str(vault),
                                     "--project", "fixture")
            self.assertEqual(diagnosed.returncode, 0, diagnosed.stderr)
            self.assertFalse(json.loads(diagnosed.stdout)["native_execution_verified"])
