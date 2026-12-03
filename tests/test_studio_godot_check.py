import tempfile
from subprocess import CompletedProcess
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.studio_godot_check import command, run, validate, verify_output


class GodotCheckTests(unittest.TestCase):
    def test_exact_summary(self):
        self.assertTrue(verify_output(0, "Suite: 27 checks, 0 failures\n", 27))

    def test_bad_summary(self):
        for value in ["", "Suite: 26 checks, 0 failures", "Suite: 27 checks, 1 failures",
                      "A: 27 checks, 0 failures\nB: 27 checks, 0 failures"]:
            self.assertFalse(verify_output(0, value, 27))

    def test_errors_even_with_zero_exit(self):
        for error in ["SCRIPT ERROR:", "ERROR:", "Parse Error:"]:
            self.assertFalse(verify_output(0, f"{error} bad\nSuite: 27 checks, 0 failures", 27))
        self.assertFalse(verify_output(1, "Suite: 27 checks, 0 failures", 27))

    def test_smoke(self):
        self.assertTrue(verify_output(0, "Godot Engine"))
        self.assertFalse(verify_output(0, "ERROR: scene load"))

    def test_render_command(self):
        p = Path("project")
        self.assertIn("--headless", command("godot", p, ["scene"]))
        rendered = command("godot", p, ["scene"], True)
        self.assertNotIn("--headless", rendered)
        self.assertEqual(rendered[1:5], ["--rendering-method", "gl_compatibility", "--audio-driver", "Dummy"])

    def test_render_requires_real_renderer_and_no_errors(self):
        for output, expected in [
            ("Godot Engine", False),
            ("OpenGL API 4.5 - Compatibility - Mesa", True),
            ("OpenGL API 4.5 - Compatibility - Mesa\nERROR: bad mesh", False),
        ]:
            with patch("tools.studio_godot_check.subprocess.run", return_value=CompletedProcess([], 0, output)):
                self.assertEqual(run("godot", Path("project"), ["scene"], render=True), expected)

    def test_missing_project(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertFalse(validate("godot", Path(directory)))

    def test_discovery_and_failure_aggregation(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            (p / "project.godot").touch()
            (p / "tests").mkdir()
            (p / "demo").mkdir()
            (p / "tests/test_a.gd").write_text("\tcheck(true, 'a')\n\tcheck(true, 'b')\n")
            (p / "demo/a.tscn").touch()
            with patch("tools.studio_godot_check.run", side_effect=[True, False, True]) as run:
                self.assertFalse(validate("godot", p))
                self.assertEqual(run.call_count, 3)
                self.assertEqual(run.call_args_list[1].args[3], 2)
                self.assertEqual(run.call_args_list[2].args[2], ["res://demo/a.tscn", "--quit-after", "30"])
                self.assertEqual(run.call_args_list[2].kwargs, {"render": False})
            with patch("tools.studio_godot_check.run", return_value=True) as run:
                self.assertTrue(validate("godot", p, render_scenes=True))
                self.assertEqual(run.call_args_list[0].kwargs, {})
                self.assertEqual(run.call_args_list[1].kwargs, {})
                self.assertEqual(run.call_args_list[2].kwargs, {"render": True})


if __name__ == "__main__":
    unittest.main()
