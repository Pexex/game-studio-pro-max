"""Compact local session snapshots. Never grants approval or executes work."""
import argparse
import hashlib
import json
import os
import re
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from tools.studio_tasks import read, task_path, blockers

FIELDS = ("summary", "decisions", "files", "tests", "blockers", "context_refs", "next_step")
MAX_CHARS = 12000


def digest(record):
    return hashlib.sha256(json.dumps(record, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode("utf-8")).hexdigest()


def checkpoint_path(vault, project, task_id, checkpoint_id):
    task = task_path(vault, project, task_id)
    if not re.fullmatch(r"CP-[0-9a-f]{32}", checkpoint_id):
        raise ValueError("Invalid checkpoint ID")
    path = task.parent.parent / "Checkpoints" / task_id / (checkpoint_id + ".md")
    root = Path(vault).resolve(strict=True)
    if not path.resolve().is_relative_to(root) or any(
        p.is_symlink() for p in [path, *path.parents] if p != root and root in p.parents
    ):
        raise ValueError("Checkpoint path must stay inside the vault without symlinks")
    return path


def validate(payload):
    if not isinstance(payload, dict) or set(payload) != set(FIELDS):
        raise ValueError("Checkpoint requires exactly: " + ", ".join(FIELDS))
    for field in ("summary", "next_step"):
        if not isinstance(payload[field], str) or not payload[field].strip():
            raise ValueError("Missing text: " + field)
    for field in set(FIELDS) - {"summary", "next_step"}:
        values = payload[field]
        if not isinstance(values, list) or len(values) > 30 or any(
            not isinstance(v, str) or not v.strip() for v in values
        ):
            raise ValueError("Expected up to 30 nonempty strings: " + field)
    return payload


def render(record):
    return (f"---\nid: {record['id']}\ntype: studio-checkpoint\nproject: {record['project']}\n"
            f"task: {record['task_id']}\ncreated: {record['created']}\n---\n"
            f"# {record['id']}\n\nHistorical snapshot; current task record remains authoritative.\n\n"
            "```json\n" + json.dumps(record, ensure_ascii=False, indent=2) + "\n```\n")


def load(path):
    body = path.read_text(encoding="utf-8")
    marker = "\n```json\n"
    if len(body) > MAX_CHARS or marker not in body or not body.endswith("\n```\n"):
        raise ValueError("Invalid checkpoint")
    record = json.loads(body.split(marker, 1)[1][:-5])
    if (record["id"] != path.stem or record["task_id"] != path.parent.name
            or record["project"] != path.parent.parent.parent.name or render(record) != body):
        raise ValueError("Inconsistent checkpoint")
    validate(record["notes"])
    return record


def save(vault, project, task_id, payload, char_budget=6000):
    if type(char_budget) is not int or not 1000 <= char_budget <= MAX_CHARS:
        raise ValueError("Character budget must be 1000..12000")
    validate(payload)
    task = read(task_path(vault, project, task_id))
    plan = task["plan"]
    record = {"schema_version": 1, "id": "CP-" + uuid.uuid4().hex,
              "project": project, "task_id": task_id,
              "created": datetime.now(timezone.utc).isoformat(),
              "task_digest": digest(task), "status": task["status"],
              "objective": plan["task"], "acceptance": plan["acceptance"],
              "owner": plan["owner"], "reviewer": plan["reviewer"],
              "notes": payload}
    body = render(record)
    if len(body) > char_budget:
        raise ValueError("Checkpoint exceeds character budget; shorten notes without losing facts")
    path = checkpoint_path(vault, project, task_id, record["id"])
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if path.exists():
            raise FileExistsError(path)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    return record


def resume(vault, project, task_id, checkpoint_id):
    record = load(checkpoint_path(vault, project, task_id, checkpoint_id))
    task = read(task_path(vault, project, task_id))
    stale = record["task_digest"] != digest(task)
    return {"stale": stale, "current_status": task["status"],
            "current_blockers": blockers(vault, project, task),
            "checkpoint": record, "authorization": "none",
            "instruction": "Reconcile stale notes with current task before action." if stale else
            "Recheck source files and current approval before action."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--task", required=True)
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("save")
    new.add_argument("--notes", required=True)
    new.add_argument("--char-budget", type=int, default=6000)
    get = sub.add_parser("resume")
    get.add_argument("id")
    args = parser.parse_args()
    try:
        if args.command == "save":
            notes = json.loads(Path(args.notes).read_text(encoding="utf-8-sig"))
            result = save(args.vault, args.project, args.task, notes, args.char_budget)
        else:
            result = resume(args.vault, args.project, args.task, args.id)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
