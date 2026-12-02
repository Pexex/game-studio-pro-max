"""Plan Godot mechanic reuse from local evidence. Never copy, approve or execute code."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

from tools.studio_composer import compose
from tools.studio_director import ROUTES

ROOT = Path(__file__).resolve().parents[1]
LAB = "examples/godot/mechanics-lab"
SUFFIXES = {".gd", ".tscn", ".godot", ".tres"}
REF = re.compile(r"""(?:\b(?:preload|load)\s*\(\s*|\bpath\s*=\s*|\brun/main_scene\s*=\s*)["']res://([^"'\r\n]+)["']""")
LIMIT = 1024 * 1024
SCOPE = {
    "movement": "CharacterBody2D platform controller, not 3D sports locomotion.",
    "collision-response": "Analytical court/net classification, not general engine collision response.",
    "projectile-ballistics": "Point-mass trajectory; no drag, spin or actual contact physics.",
    "cover-line-of-sight": "Binary wall visibility; no partial cover or fog.",
    "equipment-loadout": "Stat modifiers only; no inventory ownership or item transfer.",
    "quest-state": "One local ordered quest lifecycle; no quest graph or reward system.",
    "dialogue-choice": "Flag-gated authored graph; repeated-node replay policy needs review.",
    "save-checkpoint": "Single writer, bounded JSON and one backup; game-specific schema required.",
    "weather": "Seeded farming weather abstraction, not a general climate simulation.",
    "crop-growth": "Discrete crop growth, not a complete farming economy.",
    "action-points": "Shared integer budget; no initiative or ability-specific costs.",
}


def read_resource(root, name):
    if not isinstance(name, str) or not name.startswith(LAB + "/") or "\\" in name:
        raise ValueError("Resource outside reference lab")
    rel = PurePosixPath(name)
    if rel.as_posix() != name or ".." in rel.parts or rel.suffix not in SUFFIXES:
        raise ValueError("Invalid resource path")
    path = root
    for part in rel.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Symlink resource rejected")
    if not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError("Missing or oversized resource: " + name)
    return path.read_bytes()


def blob_id(data):
    return hashlib.sha1(("blob %d\0" % len(data)).encode("ascii") + data).hexdigest()


def evidence_status(root, manifest):
    """Conservative whole-lab snapshot check; historical evidence, not attestation."""
    if manifest.get("schema_version") != 1 or manifest.get("hash_format") != "git-blob-sha1":
        raise ValueError("Unknown evidence format")
    expected = manifest["files"]
    if not isinstance(expected, dict) or not expected or len(expected) > 512:
        raise ValueError("Invalid evidence file set")
    changed = []
    for path, digest in sorted(expected.items()):
        if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{40}", digest):
            raise ValueError("Invalid evidence digest")
        try:
            if blob_id(read_resource(root, path)) != digest:
                changed.append(path)
        except (OSError, ValueError):
            changed.append(path)
    # Ignore Godot-generated caches and UID files. New runtime files invalidate the snapshot.
    lab = root / LAB
    actual = {p.relative_to(root).as_posix() for p in lab.rglob("*")
              if p.suffix in SUFFIXES and not any(part.startswith(".")
                  for part in p.relative_to(lab).parts) and (p.is_file() or p.is_symlink())}
    changed.extend(sorted(actual - set(expected)))
    return {"matches": not changed, "changed_files": sorted(set(changed)),
            "baseline": manifest["baseline"]}


def closure(root, seeds):
    """Find literal preload/load and scene resource paths; not a GDScript parser."""
    seen = set()
    pending = list(seeds)
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        if len(seen) >= 256:
            raise ValueError("Resource closure too large")
        source = read_resource(root, path).decode("utf-8")
        seen.add(path)
        pending.extend(LAB + "/" + ref for ref in REF.findall(source))
    return sorted(seen)


def plan(root, catalog, implementations, manifest, selected=(), genres=(), styles=(),
         exclude=(), add_dependencies=True, routes=ROUTES):
    root = Path(root).resolve()
    composition = compose(catalog, routes, selected, genres[0] if genres else None,
                          exclude, add_dependencies, extra_genres=genres[1:], styles=styles)
    if implementations.get("schema_version") != 1:
        raise ValueError("Unknown implementation catalog format")
    rows = {}
    known = {m["id"] for m in catalog["mechanics"]}
    for entry in implementations["implementations"]:
        if entry["engine"] != "godot":
            continue
        key = entry["mechanic"]
        if key not in known or key in rows:
            raise ValueError("Unknown or duplicate implementation ID")
        rows[key] = entry
    verified = {}
    for entry in manifest["entries"]:
        if entry["mechanic"] in verified:
            raise ValueError("Duplicate evidence entry")
        verified[entry["mechanic"]] = entry
    snapshot = evidence_status(root, manifest)
    tasks, component_files, reference_files, tests, demos = [], set(), set(), set(), set()
    shared = {}
    missing_by_id = {}
    for item in composition["missing_dependencies"]:
        missing_by_id.setdefault(item["mechanic"], []).append(item["requires"])
    for task in composition["suggested_order"]:
        key = task["id"]
        row = rows.get(key)
        out = dict(task, missing_requires=missing_by_id.get(key, []),
                   status="pattern-only", implementation=None,
                   scope=SCOPE.get(key, "Review the reference contract against project requirements."),
                   acceptance=["Confirm state ownership, units, event order and failure behavior.",
                               "Add project-specific integration and regression tests.",
                               "Obtain human approval and independent QA review."])
        if row is not None:
            mapping = {k: row[k] for k in ("mechanic", "path", "demo", "test")}
            source = closure(root, [row["path"]])
            references = closure(root, [p for p in (row["test"], row["demo"]) if p])
            recorded = (row.get("status") == "headless-verified"
                        and row.get("evidence") == manifest["baseline"]
                        and mapping == verified.get(key)
                        and set(source + references) <= set(manifest["files"]))
            status = ("reference-verified" if recorded and snapshot["matches"] else
                      "evidence-stale" if recorded else "candidate")
            out.update(status=status, implementation=mapping,
                       target=row["target"], component_files=source,
                       reference_files=references)
            component_files.update(source)
            reference_files.update(references)
            if row["test"]:
                tests.add(row["test"])
            if row["demo"]:
                demos.add(row["demo"])
            shared.setdefault(row["path"], []).append(key)
        tasks.append(out)
    counts = {status: sum(t["status"] == status for t in tasks) for status in
              ("reference-verified", "evidence-stale", "candidate", "pattern-only")}
    return {"schema_version": 1, "status": "proposal", "authorization": "none",
            "engine": "godot", "composition": composition, "evidence": snapshot,
            "counts": counts, "tasks": tasks,
            "component_files": sorted(component_files),
            "reference_files": sorted(reference_files - component_files),
            "shared_components": [{"path": p, "mechanics": ids}
                                  for p, ids in sorted(shared.items()) if len(ids) > 1],
            "reference_tests": sorted(tests), "reference_demos": sorted(demos),
            "reference_test_commands": [
                "godot --headless --path " + LAB + " --script res://" + p.removeprefix(LAB + "/")
                for p in sorted(tests)],
            "integration_blockers": composition["missing_dependencies"],
            "approval_required": True,
            "limitations": [
                "Historical reference evidence is not proof of compatibility with a target project.",
                "Whole-lab byte fingerprint is conservative; any changed runtime file invalidates all recorded evidence.",
                "Literal preload/load and scene resource scan only; dynamic loads, autoloads, input, plugins and target collisions require review.",
                "No copying, installation, engine execution, target inspection or task approval."]}


def markdown(result):
    c = result["counts"]
    lines = ["# Godot integration proposal", "", "Not approved. No files copied.",
             "", "Reference verified: %d | stale: %d | candidate: %d | pattern only: %d" %
             (c["reference-verified"], c["evidence-stale"], c["candidate"], c["pattern-only"]),
             "", "## Dependency-ordered work"]
    for t in result["tasks"]:
        lines += ["- **" + t["id"] + "** — " + t["status"] + " / " + t["owner"],
                  "  - " + t["scope"], "  - Pattern: " + t["pattern"]]
        if t["implementation"]:
            lines.append("  - Reference: " + t["implementation"]["path"])
        if t["missing_requires"]:
            lines.append("  - Missing: " + ", ".join(t["missing_requires"]))
    lines += ["", "## Reference regression commands", *["- " + x for x in result["reference_test_commands"]],
              "", "## Design review"]
    lines += ["- " + w["review"] for w in result["composition"]["review_warnings"]]
    lines += ["- " + w["review"] for w in result["composition"]["style_reviews"]]
    lines += ["", "## Limits", *["- " + x for x in result["limitations"]]]
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--genre", action="append", default=[])
    p.add_argument("--style", action="append", default=[])
    p.add_argument("--mechanic", action="append", default=[])
    p.add_argument("--exclude", action="append", default=[])
    p.add_argument("--no-dependencies", action="store_true")
    p.add_argument("--format", choices=("json", "markdown"), default="json")
    a = p.parse_args()
    try:
        def load(name):
            return json.loads((ROOT / "core/library" / name).read_text(encoding="utf-8"))
        result = plan(ROOT, load("catalog.json"), load("implementations.json"),
                      load("godot_evidence.json"), a.mechanic, a.genre, a.style,
                      a.exclude, not a.no_dependencies)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.exit(2, "Error: %s\n" % exc)
    print(markdown(result) if a.format == "markdown" else json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
