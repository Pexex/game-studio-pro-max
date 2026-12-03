"""Offline, explainable context selection for an existing project task.

No embeddings, inference, index writes, cross-project search or task mutation.
Automatic optional notes are limited to directories declared in the task plan.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import unicodedata

from tools.studio_checkpoint import digest
from tools.studio_pack import ROOT, SKILL, catalog, safe_file
from tools.studio_tasks import read, task_path

MAX_BYTES = 65536
MAX_ENTRIES = 1500
MAX_NOTES = 250
MAX_DEPTH = 6
EXCLUDED = {"tasks", "checkpoints", "archive", "archives", "99-archive",
            "agent memory", "07-agent memory", "shared memory", "private", "secrets",
            "node_modules", "__pycache__"}
STOP = set("""a an and are as at be by do for from has have in into is it of on or
that the this to use using was were will with without you your task project
game games implement implementation design system systems create update
test tests evidence required should must can all new current
o os a as de da das do dos e em um uma uns umas para por com sem que
no na nos nas ao aos se sua seu suas seus ser ter esta este isso
jogo jogos tarefa projeto criar desenvolver implementar sistema sistemas
teste testes evidencia evidencias novo nova atual deve devem""".split())


def words(text):
    normalized = "".join(c for c in unicodedata.normalize("NFKD", text.casefold())
                         if not unicodedata.combining(c))
    return set(re.findall(r"[^\W_]+", normalized)) - STOP


def terms_for(plan):
    values = [plan[k] for k in ("task", "acceptance")]
    if any(not isinstance(v, str) or not v.strip() or len(v) > 12000 for v in values):
        raise ValueError("Invalid task or acceptance text")
    return {w for w in words(" ".join(values)) if 2 <= len(w) <= 64}


def safe_relative(name):
    if not isinstance(name, str) or not 1 <= len(name) <= 512 or "\\" in name:
        raise ValueError("Invalid project-relative path")
    rel = PurePosixPath(name)
    if (not rel.parts or rel.is_absolute() or rel.as_posix() != name
            or any(p.startswith(".") or p.casefold() in EXCLUDED or
                   p.endswith((" ", ".")) or ":" in p or any(ord(c) < 32 for c in p)
                   for p in rel.parts)):
        raise ValueError("Excluded or ambiguous project path")
    return rel


def note_file(root, name):
    safe_relative(name)
    return safe_file(root, name)


def read_note(root, name):
    path = note_file(root, name)
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Project note exceeds size limit")
    # Match the packer's decoded text digest on CRLF as well as LF.
    return raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")


def note_lists(plan, root, required, optional=()):
    declared = plan.get("required_context_notes", [])
    for seq in (declared, required, optional):
        if not isinstance(seq, (list, tuple)) or len(seq) > 10:
            raise ValueError("Expected at most ten explicit notes per list")
        for name in seq:
            safe_relative(name)
    mandatory = list(dict.fromkeys([*declared, *required]))
    extra = [p for p in dict.fromkeys(optional) if p not in mandatory]
    if not 1 <= len(mandatory) <= 10:
        raise ValueError("Expected 1–10 mandatory project notes")
    for name in mandatory + extra:
        read_note(root, name)
    return mandatory, extra


def allowed_roots(plan, root):
    names = plan.get("context_note_roots", [])
    if not isinstance(names, list) or len(names) > 8:
        raise ValueError("Expected up to eight declared context directories")
    root = Path(root).resolve(strict=True)
    directories = []
    for name in names:
        rel = safe_relative(name)
        path = root
        for part in rel.parts:
            path = path / part
            if path.is_symlink():
                raise ValueError("Symlink context directory")
        if not path.is_dir() or not path.resolve().is_relative_to(root):
            raise ValueError("Missing or invalid context directory")
        directories.append(path)
    if len(set(directories)) != len(directories):
        raise ValueError("Duplicate context directory")
    return sorted(directories)


def inactive(text):
    # A narrow metadata convention, not a general YAML parser.
    if text.startswith("---\n") and "\n---\n" in text[4:]:
        header = text[4:].split("\n---\n", 1)[0]
        return bool(re.search(r"(?im)^status:\s*['\"]?(?:draft|superseded|archived|rejected|obsolete)['\"]?\s*$", header))
    return False


def rank_notes(plan, root, excluded=(), limit=10):
    if type(limit) is not int or not 0 <= limit <= 10:
        raise ValueError("Invalid optional note limit")
    root = Path(root).resolve(strict=True)
    terms = terms_for(plan)
    dirs = allowed_roots(plan, root)
    seen_dirs, seen_files = set(), set(excluded)
    counts = {"entries": 0, "notes": 0, "inactive": 0, "oversize_or_invalid": 0}
    rows = []

    def walk(directory, depth):
        if directory in seen_dirs:
            return
        if depth > MAX_DEPTH:
            raise ValueError("Context directory depth exceeded; narrow the declared roots")
        seen_dirs.add(directory)
        # Bound enumeration before sorting, including non-Markdown entries.
        entries = []
        with os.scandir(directory) as stream:
            for entry in stream:
                counts["entries"] += 1
                if counts["entries"] > MAX_ENTRIES:
                    raise ValueError("Context scan entry limit exceeded; narrow the declared roots")
                entries.append(entry)
        for entry in sorted(entries, key=lambda e: e.name):
            path = Path(entry.path)
            rel = path.relative_to(root).as_posix()
            try:
                safe_relative(rel)
            except ValueError:
                continue
            if entry.is_symlink():
                continue
            if entry.is_dir(follow_symlinks=False):
                walk(path, depth + 1)
            elif entry.is_file(follow_symlinks=False) and path.suffix == ".md" and rel not in seen_files:
                seen_files.add(rel)
                counts["notes"] += 1
                if counts["notes"] > MAX_NOTES:
                    raise ValueError("Context note limit exceeded; narrow the declared roots")
                try:
                    body = read_note(root, rel)
                except (ValueError, UnicodeError, OSError):
                    counts["oversize_or_invalid"] += 1
                    continue
                if inactive(body):
                    counts["inactive"] += 1
                    continue
                path_hits = terms & words(rel.removesuffix(".md"))
                body_hits = terms & words(body)
                score = 3 * len(path_hits) + len(body_hits)
                if score:
                    rows.append({"path": rel, "score": score,
                                 "matched_terms": sorted(path_hits | body_hits)[:12],
                                 "chars": len(body),
                                 "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest()})

    for directory in dirs:
        walk(directory, 0)
    rows.sort(key=lambda r: (-r["score"], r["chars"], r["path"]))
    return {"candidates": rows[:limit], "matched_count": len(rows),
            "scan": counts, "declared_roots": plan.get("context_note_roots", [])}


def suggest_skills(plan, root=ROOT, phase="owner"):
    if phase not in ("owner", "review"):
        raise ValueError("Unknown context phase")
    role = plan["owner"] if phase == "owner" else plan["reviewer"]
    if not role:
        raise ValueError("No role for this phase")
    registry_path = Path(root) / "core/agents/registry.json"
    with registry_path.open("rb") as stream:
        raw = stream.read(1048577)
    if len(raw) > 1048576:
        raise ValueError("Role registry exceeds limit")
    registry = json.loads(raw.decode("utf-8"))
    if registry["schema_version"] != "1.0":
        raise ValueError("Unknown role registry")
    roles = [r for r in registry["roles"] if r["id"] == role]
    if len(roles) != 1:
        raise ValueError("Unknown role")
    paths = plan["context_paths"]
    approved = sorted(set(p for p in paths if SKILL.fullmatch(p)))
    terms = terms_for(plan)
    rows = []
    for skill in catalog(root):
        if skill["path"] in approved or skill["name"] not in roles[0]["skills"]:
            continue
        name_hits = terms & words(skill["name"])
        desc_hits = terms & words(skill["description"])
        score = 3 * len(name_hits) + len(desc_hits)
        if name_hits or len(desc_hits) >= 2:
            rows.append({"id": skill["name"], "path": skill["path"], "score": score,
                         "matched_terms": sorted(name_hits | desc_hits)[:12]})
    rows.sort(key=lambda r: (-r["score"], r["id"]))
    return {"role": role, "approved_skills": approved, "suggested_skills": rows[:5],
            "requires_plan_approval": True}


def propose(vault, project, task_id, required_notes, optional_notes=(), *,
            phase="owner", root=ROOT):
    path = task_path(vault, project, task_id)
    task = read(path)
    plan = task["plan"]
    project_root = path.parent.parent
    required, explicit = note_lists(plan, project_root, required_notes, optional_notes)
    from tools.studio_memory import required_sources
    memory = required_sources(project_root, plan)
    ranked = rank_notes(plan, project_root, required + explicit, 10 - len(explicit))
    return {"status": "proposal", "task_id": task_id, "task_sha256": digest(task),
            "required_notes": required, "required_memory_ids": list(memory), "explicit_optional_notes": explicit,
            "suggested_optional_notes": ranked["candidates"],
            "matched_count": ranked["matched_count"], "scan": ranked["scan"],
            "declared_roots": ranked["declared_roots"],
            **suggest_skills(plan, root, phase),
            "authorization": "none",
            "limitations": "Lexical relevance is not semantic completeness or approval. No automatic required-note inference, skill addition, archive search, cache claim or token estimate. Review decisions and required sources explicitly."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--phase", choices=("owner", "review"), default="owner")
    p.add_argument("--required-note", action="append", default=[])
    p.add_argument("--note", action="append", default=[])
    a = p.parse_args()
    try:
        result = propose(a.vault, a.project, a.task, a.required_note, a.note, phase=a.phase)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.exit(2, "Context proposal refused: %s\n" % exc)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
