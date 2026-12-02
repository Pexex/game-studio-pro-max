"""Project-local, reviewed shared memory. No inference or automatic promotion."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata
import uuid

from tools.studio_checkpoint import digest
from tools.studio_tasks import read, task_path, now

DIRECTORY = "Shared Memory"
KINDS = ("decision", "failure", "component", "learning", "hypothesis")
MAX_BYTES = 1048576
MAX_RECORDS = 300
ID = re.compile(r"MEM-[0-9a-f]{32}\Z")
TOPIC = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
FIELDS = {"kind", "topic", "claim", "evidence", "supersedes"}
KEYS = FIELDS | {"id", "source_task", "source_task_sha256", "source_plan_sha256",
                 "author", "created", "status", "review", "superseded_by"}
MARKER = "\n" + chr(96)*3 + "json\n"
END = "\n" + chr(96)*3 + "\n"


def text(value, limit):
    return isinstance(value, str) and 0 < len(value.strip()) <= len(value) <= limit


def mem_id(value):
    return isinstance(value, str) and ID.fullmatch(value) is not None


def normalized(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def validate_payload(payload):
    if not isinstance(payload, dict) or set(payload) != FIELDS:
        raise ValueError("Expected exact memory proposal fields")
    if (payload["kind"] not in KINDS or not text(payload["topic"], 64)
            or not TOPIC.fullmatch(payload["topic"]) or not text(payload["claim"], 1600)
            or (payload["supersedes"] is not None and not mem_id(payload["supersedes"]))):
        raise ValueError("Invalid memory kind, topic, claim or replacement")
    evidence = payload["evidence"]
    if (not isinstance(evidence, list) or len(evidence) > 5
            or any(not text(e, 300) for e in evidence)
            or (payload["kind"] != "hypothesis" and not evidence)):
        raise ValueError("Evidence references required for non-hypotheses")
    return payload


def registry_path(root):
    root = Path(root).resolve(strict=True)
    directory = root / DIRECTORY
    path = directory / "Registry.md"
    if directory.is_symlink() or path.is_symlink():
        raise ValueError("Memory registry cannot use symlinks")
    return path


def render(project, rows):
    data = {"schema_version": 1, "project": project, "records": rows}
    return ("---\ntype: studio-shared-memory\nproject: " + project +
            "\n---\n# Shared memory registry\n\nMachine-managed. Proposals and historical records are not active knowledge. "
            "Use studio_memory to review or retrieve approved entries.\n" +
            MARKER + json.dumps(data, ensure_ascii=False, indent=2) + END)


def validate_records(rows):
    if not isinstance(rows, list) or len(rows) > MAX_RECORDS:
        raise ValueError("Memory record capacity exceeded")
    by_id, active = {}, set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != KEYS or not mem_id(row["id"]) or row["id"] in by_id:
            raise ValueError("Invalid or duplicate memory record")
        validate_payload({k: row[k] for k in FIELDS})
        if (not isinstance(row["source_task"], str) or not re.fullmatch(r"TASK-[0-9a-f]{32}", row["source_task"])
                or any(not isinstance(row[k], str) or not re.fullmatch(r"[0-9a-f]{64}", row[k])
                       for k in ("source_task_sha256", "source_plan_sha256"))
                or not text(row["author"], 64) or not text(row["created"], 64)
                or row["status"] not in ("proposed", "approved", "rejected", "superseded")):
            raise ValueError("Invalid memory provenance or status")
        review = row["review"]
        if row["status"] == "proposed":
            if review is not None:
                raise ValueError("Unreviewed memory has review data")
        elif (not isinstance(review, dict) or set(review) != {"actor", "at", "note"}
              or review["actor"] != "executive-producer" or not text(review["at"], 64)
              or not text(review["note"], 500)):
            raise ValueError("Invalid memory review")
        if row["status"] in ("approved", "superseded") and row["kind"] == "hypothesis":
            raise ValueError("Hypothesis cannot become active knowledge")
        if row["status"] == "approved":
            key = (row["kind"], row["topic"])
            if key in active:
                raise ValueError("Conflicting active memory")
            active.add(key)
        if row["status"] == "superseded":
            if not mem_id(row["superseded_by"]):
                raise ValueError("Missing replacement")
        elif row["superseded_by"] is not None:
            raise ValueError("Unexpected replacement")
        by_id[row["id"]] = row
    for row in rows:
        if row["supersedes"] is not None:
            old = by_id.get(row["supersedes"])
            if old is None or old is row or (old["kind"], old["topic"]) != (row["kind"], row["topic"]):
                raise ValueError("Invalid replacement reference")
            if row["status"] in ("approved", "superseded") and old["superseded_by"] != row["id"]:
                raise ValueError("Replacement chain mismatch")
        if row["superseded_by"] is not None:
            new = by_id.get(row["superseded_by"])
            if new is None or new["supersedes"] != row["id"] or new["status"] not in ("approved", "superseded"):
                raise ValueError("Broken replacement chain")
        seen = {row["id"]}
        old_id = row["supersedes"]
        while old_id is not None:
            if old_id in seen or old_id not in by_id:
                raise ValueError("Cyclic or missing replacement")
            seen.add(old_id)
            old_id = by_id[old_id]["supersedes"]
    return rows


def records(root):
    path = registry_path(root)
    if not path.exists():
        return []
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Memory registry exceeds byte limit")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    if MARKER not in body or not body.endswith(END):
        raise ValueError("Invalid memory registry")
    data = json.loads(body.split(MARKER, 1)[1][:-len(END)])
    project = Path(root).name
    if (not isinstance(data, dict) or set(data) != {"schema_version", "project", "records"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or data["project"] != project or render(project, data["records"]) != body):
        raise ValueError("Inconsistent memory registry")
    return validate_records(data["records"])


def project_root(vault, project):
    root = task_path(vault, project, "TASK-" + "0"*32).parent.parent
    if not root.is_dir():
        raise ValueError("Project must exist")
    return root


@contextmanager
def locked(root):
    path = registry_path(root)
    path.parent.mkdir(exist_ok=True)
    lock = path.with_suffix(".lock")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.close(fd)
        yield path
    finally:
        lock.unlink()


def save(path, rows):
    validate_records(rows)
    raw = render(path.parent.parent.name, rows).encode("utf-8")
    if len(raw) > MAX_BYTES:
        raise ValueError("Memory registry exceeds byte limit")
    fd, name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def active_for(rows, payload):
    return next((r for r in rows if r["status"] == "approved"
                 and (r["kind"], r["topic"]) == (payload["kind"], payload["topic"])), None)


def check_replacement(rows, payload):
    old = active_for(rows, payload)
    if payload["supersedes"] != (old["id"] if old else None):
        raise ValueError("Active topic conflict; explicitly identify current memory to replace")
    if old and normalized(old["claim"]) == normalized(payload["claim"]):
        raise ValueError("Duplicate active claim")
    return old


def propose(vault, project, task_id, actor, payload):
    validate_payload(payload)
    root = project_root(vault, project)
    with locked(root) as path:
        task = read(task_path(vault, project, task_id))
        if (task["status"] not in ("in_progress", "submitted", "reviewed", "done")
                or actor is None or actor not in (task["plan"]["owner"], task["plan"]["reviewer"], "chief-knowledge-officer")):
            raise ValueError("Memory proposal needs a source task and eligible role")
        rows = records(root)
        check_replacement(rows, payload)
        if any(r["status"] == "proposed" and (r["kind"], r["topic"], normalized(r["claim"])) ==
               (payload["kind"], payload["topic"], normalized(payload["claim"])) for r in rows):
            raise ValueError("Duplicate pending claim")
        row = {**payload, "id": "MEM-" + uuid.uuid4().hex, "source_task": task_id,
               "source_task_sha256": digest(task), "source_plan_sha256": digest(task["plan"]),
               "author": actor, "created": now(), "status": "proposed",
               "review": None, "superseded_by": None}
        save(path, rows + [row])
    return row


def review(vault, project, memory_id, action, actor, note):
    if not mem_id(memory_id) or action not in ("approve", "reject") or actor != "executive-producer" or not text(note, 500):
        raise ValueError("Explicit producer review and rationale required")
    root = project_root(vault, project)
    with locked(root) as path:
        rows = records(root)
        row = next((r for r in rows if r["id"] == memory_id), None)
        if row is None or row["status"] != "proposed":
            raise ValueError("Only pending memory may be reviewed")
        if action == "approve":
            task = read(task_path(vault, project, row["source_task"]))
            if (row["kind"] == "hypothesis" or task["status"] != "done"
                    or digest(task["plan"]) != row["source_plan_sha256"]):
                raise ValueError("Approval requires closed source task, unchanged plan and non-hypothesis evidence")
            old = check_replacement(rows, row)
            if old:
                old.update(status="superseded", superseded_by=memory_id)
        row.update(status="approved" if action == "approve" else "rejected",
                   review={"actor": actor, "at": now(), "note": note})
        save(path, rows)
    return row


def compact(row):
    return {k: row[k] for k in ("id", "kind", "topic", "claim", "evidence",
                                "source_task", "source_task_sha256", "source_plan_sha256",
                                "author", "status", "review", "supersedes")}


def required_sources(root, plan):
    ids = plan.get("required_memory_ids", [])
    if not isinstance(ids, list) or len(ids) > 8 or any(not mem_id(i) for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("Expected up to eight unique memory IDs")
    if not ids:
        return {}
    active = {r["id"]: r for r in records(root) if r["status"] == "approved"}
    if any(i not in active for i in ids):
        raise ValueError("Required memory is missing, unapproved or superseded; reconcile task plan")
    return {i: json.dumps(compact(active[i]), ensure_ascii=False, sort_keys=True, indent=2) for i in ids}


def query(vault, project, *, kind=None, topic=None, memory_id=None, limit=5):
    if (kind is not None and kind not in KINDS or topic is not None and
            (not text(topic, 64) or not TOPIC.fullmatch(topic)) or
            memory_id is not None and not mem_id(memory_id) or type(limit) is not int or not 1 <= limit <= 5):
        raise ValueError("Invalid memory query")
    rows = records(project_root(vault, project))
    matches = [r for r in rows if r["status"] == "approved" and
               (kind is None or r["kind"] == kind) and (topic is None or r["topic"] == topic)
               and (memory_id is None or r["id"] == memory_id)]
    return {"items": [compact(r) for r in matches[-limit:][::-1]], "total": len(matches),
            "pending_count": sum(r["status"] == "proposed" for r in rows),
            "authorization": "none",
            "limitations": "Reviewed claims and evidence references, not independently verified facts. No automatic cross-project promotion."}


def audit(vault, project):
    rows = records(project_root(vault, project))
    groups = {}
    for row in rows:
        if row["status"] == "proposed":
            groups.setdefault((row["kind"], row["topic"]), []).append(row["id"])
    return {"counts": {s: sum(r["status"] == s for r in rows)
                       for s in ("proposed", "approved", "rejected", "superseded")},
            "competing_proposals": [{"kind": k[0], "topic": k[1], "ids": ids}
                                    for k, ids in sorted(groups.items()) if len(ids) > 1],
            "records": rows, "authorization": "none"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault", required=True)
    p.add_argument("--project", required=True)
    sub = p.add_subparsers(dest="command", required=True)
    new = sub.add_parser("propose")
    new.add_argument("--task", required=True)
    new.add_argument("--actor", required=True)
    new.add_argument("--payload", type=Path, required=True)
    for action in ("approve", "reject"):
        cmd = sub.add_parser(action)
        cmd.add_argument("memory_id")
        cmd.add_argument("--actor", required=True)
        cmd.add_argument("--note", required=True)
    listing = sub.add_parser("query")
    listing.add_argument("--kind", choices=KINDS)
    listing.add_argument("--topic")
    listing.add_argument("--memory-id")
    sub.add_parser("audit")
    a = p.parse_args()
    try:
        if a.command == "propose":
            with a.payload.open("rb") as stream:
                raw = stream.read(16385)
            if len(raw) > 16384:
                raise ValueError("Proposal exceeds byte limit")
            result = propose(a.vault, a.project, a.task, a.actor, json.loads(raw.decode("utf-8")))
        elif a.command in ("approve", "reject"):
            result = review(a.vault, a.project, a.memory_id, a.command, a.actor, a.note)
        elif a.command == "query":
            result = query(a.vault, a.project, kind=a.kind, topic=a.topic, memory_id=a.memory_id)
        else:
            result = audit(a.vault, a.project)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.exit(2, "Memory operation refused: %s\n" % exc)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
