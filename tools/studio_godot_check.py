"""Run Godot candidate tests and scene smoke checks; fail closed on script errors."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

ERROR = re.compile(r"(?m)^\s*(?:SCRIPT ERROR:|ERROR:|Parse Error:)")
SUMMARY = re.compile(r"(?m)^.*?: (\d+) checks, (\d+) failures\s*$")
CHECK = re.compile(r"(?m)^\s*check\(")


def verify_output(returncode, output, expected=None):
    if returncode != 0 or ERROR.search(output):
        return False
    if expected is None:
        return True
    return SUMMARY.findall(output) == [(str(expected), "0")]


def command(godot, project, args, render=False):
    mode = ["--rendering-method", "gl_compatibility", "--audio-driver", "Dummy"] if render else ["--headless"]
    return [godot, *mode, "--path", str(project), *args]


def run(godot, project, args, expected=None, *, render=False):
    cmd = command(godot, project, args, render)
    print("Running:", cmd, flush=True)
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding="utf-8", errors="replace", timeout=90)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"Execution failed: {exc}", file=sys.stderr)
        return False
    print(result.stdout, end="" if result.stdout.endswith("\n") else "\n", flush=True)
    if render and not re.search(r"(?m)^OpenGL API ", result.stdout):
        print("Expected OpenGL renderer banner missing", file=sys.stderr)
        return False
    return verify_output(result.returncode, result.stdout, expected)


def validate(godot, project, *, render_scenes=False):
    project = project.resolve()
    tests = sorted((project / "tests").glob("test_*.gd"))
    scenes = sorted((project / "demo").glob("*.tscn"))
    if not (project / "project.godot").is_file() or not tests or not scenes:
        print("Missing project, tests or scenes", file=sys.stderr)
        return False
    failures = []
    checks = 0
    if not run(godot, project, ["--editor", "--import"]):
        failures.append("editor import")
    for test in tests:
        expected = len(CHECK.findall(test.read_text(encoding="utf-8")))
        checks += expected
        if expected == 0 or not run(godot, project, ["--script", "res://" + test.relative_to(project).as_posix()], expected):
            failures.append(test.name)
    for scene in scenes:
        if not run(godot, project, ["res://" + scene.relative_to(project).as_posix(), "--quit-after", "30"], render=render_scenes):
            failures.append(scene.name)
    print(f"Discovered {len(tests)} suites, {checks} written checks, {len(scenes)} scenes")
    print("Failed:", ", ".join(failures) if failures else "none")
    return not failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--project", type=Path, default=Path("examples/godot/mechanics-lab"))
    parser.add_argument("--render-scenes", action="store_true", help="Use real OpenGL scene rendering; requires a display or Xvfb")
    args = parser.parse_args()
    return 0 if validate(args.godot, args.project, render_scenes=args.render_scenes) else 1


if __name__ == "__main__":
    raise SystemExit(main())
