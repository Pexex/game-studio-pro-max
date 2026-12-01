"""Local Markdown task lifecycle; no network, AI calls or authentication."""
import argparse
import json
import os
import re
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def task_path(vault, project, task_id):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", project):
        raise ValueError("Invalid project slug")
    if not re.fullmatch(r"TASK-[0-9a-f]{32}", task_id):
        raise ValueError("Invalid task ID")
    root = Path(vault).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Vault must be an existing directory")
    path = root / "03-Projects" / project / "Tasks" / (task_id + ".md")
    if not path.resolve().is_relative_to(root) or any(p.is_symlink() for p in [path, *path.parents] if p != root and root in p.parents):
        raise ValueError("Task paths must not use symlinks or escape the vault")
    return path


def render(record):
    p = record["plan"]
    reviewer = p["reviewer"] or "none"
    return (f"---\nid: {record['id']}\ntype: studio-task\nstatus: {record['status']}\n"
            f"project: {record['project']}\nowner: {p['owner']}\nreviewer: {reviewer}\n---\n"
            f"# {record['id']}\n\n"
            "Machine-managed record; use studio_tasks.py to update. The JSON below is canonical.\n\n"
            "```json\n" + json.dumps(record, ensure_ascii=False, indent=2) + "\n```\n")


def read(path):
    body = path.read_text(encoding="utf-8")
    marker = "\n```json\n"
    if marker not in body or not body.endswith("\n```\n"):
        raise ValueError("Invalid task record")
    record = json.loads(body.split(marker, 1)[1][:-5])
    if record["id"] != path.stem or record["project"] != path.parent.parent.name or render(record) != body:
        raise ValueError("Task record was modified outside the CLI")
    return record


def write(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(render(record))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def create(vault, project, plan):
    if plan.get("status") != "proposed" or plan.get("cost_policy") != "free-only" or plan.get("approval_required") is not True:
        raise ValueError("Expected a free-only proposed plan requiring approval")
    for key in ("owner", "task", "acceptance"):
        if not isinstance(plan.get(key), str) or not plan[key].strip():
            raise ValueError("Missing plan field: " + key)
    for role in (plan["owner"], plan.get("reviewer")):
        if role is not None and (not isinstance(role, str) or not re.fullmatch(r"[a-z0-9-]+", role)):
            raise ValueError("Invalid role")
    if "reviewer" not in plan or plan["owner"] in ("executive-producer", plan["reviewer"]) or plan["reviewer"] == "executive-producer":
        raise ValueError("Invalid reviewer or owner")
    task_id = "TASK-" + uuid.uuid4().hex
    path = task_path(vault, project, task_id)
    record = {"schema_version": 1, "id": task_id, "project": project, "status": "proposed",
              "plan": plan, "events": [{"at": now(), "action": "create", "actor": "studio-director", "note": "Proposed; approval pending"}]}
    write(path, record)
    return record


def transition(vault, project, task_id, action, actor, note):
    if not note.strip():
        raise ValueError("A decision or evidence note is required")
    path = task_path(vault, project, task_id)
    lock = path.with_suffix(".lock")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.close(fd)
        record = read(path)
        owner, reviewer = record["plan"]["owner"], record["plan"]["reviewer"]
        rules = {
            "approve": ("proposed", "approved", "executive-producer"),
            "start": ("approved", "in_progress", owner),
            "submit": ("in_progress", "submitted", owner),
            "accept": ("submitted", "reviewed", reviewer),
            "reject": ("submitted", "in_progress", reviewer),
            "close": ("reviewed" if reviewer else "submitted", "done", "executive-producer"),
        }
        before, after, required_actor = rules[action]
        if required_actor is None or actor != required_actor or record["status"] != before:
            raise ValueError("Invalid transition, actor or current status")
        record["events"].append({"at": now(), "action": action, "actor": actor, "note": note})
        record["status"] = after
        write(path, record)
        return record
    finally:
        lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", required=True)
    parser.add_argument("--project", required=True)
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("create")
    new.add_argument("--plan", required=True, help="UTF-8 JSON file from studio_director.py")
    show = sub.add_parser("show")
    show.add_argument("id")
    for action in ("approve", "start", "submit", "accept", "reject", "close"):
        cmd = sub.add_parser(action)
        cmd.add_argument("id")
        cmd.add_argument("--actor", required=True)
        cmd.add_argument("--note", required=True)
    args = parser.parse_args()
    try:
        if args.command == "create":
            record = create(args.vault, args.project, json.loads(Path(args.plan).read_text(encoding="utf-8-sig")))
        elif args.command == "show":
            record = read(task_path(args.vault, args.project, args.id))
        else:
            record = transition(args.vault, args.project, args.id, args.command, args.actor, args.note)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(json.dumps(record, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
