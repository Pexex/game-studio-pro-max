"""Local context manifests and lossless selection; no model calls."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ROOT = Path(__file__).resolve().parents[1]
POLICY = "AGENTS.md"
ROLE = re.compile(r"core/agents/[a-z0-9-]+\.md\Z")
SKILL = re.compile(r"\.agents/skills/[a-z0-9-]+/SKILL\.md\Z")


def safe_file(root, relative):
    root = Path(root).resolve(strict=True)
    if not isinstance(relative, str) or "\\" in relative:
        raise ValueError("Use relative POSIX paths")
    rel = PurePosixPath(relative)
    if rel.is_absolute() or not rel.parts or ".." in rel.parts or rel.suffix != ".md":
        raise ValueError("Invalid Markdown path")
    path = root.joinpath(*rel.parts)
    if not path.resolve().is_relative_to(root) or any(
        p.is_symlink() for p in [path, *path.parents] if p != root and root in p.parents
    ):
        raise ValueError("Symlink or path outside root")
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


def catalog(root=ROOT):
    result = []
    for path in sorted((Path(root) / ".agents/skills").glob("*/SKILL.md")):
        rel = path.relative_to(root).as_posix()
        with safe_file(root, rel).open(encoding="utf-8") as stream:
            header = stream.read(4096).split("\n---\n", 1)
        if len(header) != 2 or not header[0].startswith("---\n"):
            raise ValueError("Missing skill frontmatter: " + rel)
        description = re.search(r"^description:\s*(.+)$", header[0], re.M)
        if not description:
            raise ValueError("Missing skill description: " + rel)
        result.append({"name": path.parent.name, "path": rel,
                       "description": description.group(1)})
    return result


def make_pack(plan, vault, required_notes, optional_notes, budget=12000, root=ROOT):
    if type(budget) is not int or not 1000 <= budget <= 200000:
        raise ValueError("Character budget must be 1000..200000")
    if plan.get("cost_policy") != "free-only" or plan.get("approval_required") is not True:
        raise ValueError("Expected a supervised free-only plan")
    paths = plan.get("context_paths")
    if not isinstance(paths, list) or not paths or any(
        not isinstance(p, str) or not (ROLE.fullmatch(p) or SKILL.fullmatch(p)) for p in paths
    ):
        raise ValueError("Invalid plan context paths")
    for field in ("task", "acceptance", "owner"):
        if not isinstance(plan.get(field), str) or not plan[field].strip():
            raise ValueError("Missing plan field: " + field)
    if f"core/agents/{plan['owner']}.md" not in paths:
        raise ValueError("Owner contract missing from plan")
    if plan.get("reviewer") and f"core/agents/{plan['reviewer']}.md" not in paths:
        raise ValueError("Reviewer contract missing from plan")
    if not required_notes:
        raise ValueError("Explicit project-state note required")
    from tools.studio_memory import required_sources, DIRECTORY
    memory = required_sources(vault, plan)
    if any(DIRECTORY.casefold() in [part.casefold() for part in PurePosixPath(p).parts]
           for p in [*required_notes, *optional_notes]):
        raise ValueError("Use approved memory IDs, not raw memory registry notes")
    sources = [("studio", POLICY, True), *[("studio", p, True) for p in paths],
               *[("vault", p, True) for p in required_notes],
               *[("memory", p, True) for p in memory],
               *[("vault", p, False) for p in optional_notes]]
    manifest, blocks, seen_paths, included_hashes = [], [], set(), set()
    task = json.dumps({k: plan.get(k) for k in ("task", "acceptance", "owner", "reviewer", "status", "cost_policy")},
                      ensure_ascii=False, sort_keys=True, indent=2)
    block = "\n--- SOURCE plan:task (proposal, not authorization) ---\n" + task + "\n"
    used = len(block)
    if used > budget:
        raise ValueError("Task brief exceeds budget")
    blocks.append(block)
    manifest.append({"key": "plan:task", "sha256": hashlib.sha256(task.encode("utf-8")).hexdigest(),
                     "chars": len(task), "required": True, "status": "included"})
    for scope, rel, required in sources:
        key = scope + ":" + rel
        if key in seen_paths:
            continue
        seen_paths.add(key)
        content = memory[rel] if scope == "memory" else safe_file(root if scope == "studio" else vault, rel).read_text(encoding="utf-8")
        sha = hashlib.sha256(content.encode("utf-8")).hexdigest()
        block = f"\n--- SOURCE {key} ---\n{content}\n"
        entry = {"key": key, "sha256": sha, "chars": len(content), "required": required}
        if not required and sha in included_hashes:
            entry["status"] = "duplicate"
        elif used + len(block) > budget:
            if required:
                raise ValueError("Required context exceeds budget: " + key)
            entry["status"] = "over_budget"
        else:
            entry["status"] = "included"
            blocks.append(block)
            used += len(block)
            included_hashes.add(sha)
        manifest.append(entry)
    return {"schema_version": 1, "budget_chars": budget, "context_chars": used,
            "manifest": manifest, "context": "".join(blocks), "authorization": "none"}


def delta(previous, current):
    """Compare selected source sets; never assume old text is cached."""
    old = {e["key"]: e["sha256"] for e in previous["manifest"]}
    new = {e["key"]: e["sha256"] for e in current["manifest"]}
    def compare(a, b):
        return {"added": sorted(b.keys() - a.keys()), "removed": sorted(a.keys() - b.keys()),
                "changed": sorted(k for k in a.keys() & b.keys() if a[k] != b[k]),
                "unchanged": sorted(k for k in a.keys() & b.keys() if a[k] == b[k])}
    old_included = {e["key"]: e["sha256"] for e in previous["manifest"] if e["status"] == "included"}
    new_included = {e["key"]: e["sha256"] for e in current["manifest"] if e["status"] == "included"}
    return {**compare(old, new), "included": compare(old_included, new_included),
            "cache_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("catalog")
    pack = sub.add_parser("pack")
    pack.add_argument("--plan", required=True)
    pack.add_argument("--vault", required=True)
    pack.add_argument("--required-note", action="append", required=True)
    pack.add_argument("--note", action="append", default=[])
    pack.add_argument("--budget", type=int, default=12000)
    diff = sub.add_parser("delta")
    diff.add_argument("previous")
    diff.add_argument("current")
    args = parser.parse_args()
    def load(path):
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    try:
        if args.command == "catalog":
            result = catalog()
        elif args.command == "pack":
            result = make_pack(load(args.plan), args.vault, args.required_note, args.note, args.budget)
        else:
            result = delta(load(args.previous), load(args.current))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
