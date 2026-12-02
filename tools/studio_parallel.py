"""Conservative local scheduling and conflict checks; no native agent launch."""
import argparse
import json
from pathlib import PurePosixPath
import re

from tools.studio_tasks import task_path, read, blockers, scheduling
from tools.studio_checkpoint import digest

MAX_ACTIVE = 4
MAX_TASKS = 250


def path_keys(values):
    if not isinstance(values, list) or len(values) > 30:
        raise ValueError("Expected up to 30 exact paths")
    keys = []
    for value in values:
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_./ -]{1,240}", value):
            raise ValueError("Invalid parallel scope path")
        rel = PurePosixPath(value)
        if (not rel.parts or rel.is_absolute() or rel.as_posix() != value
                or any(p.startswith(".") or p.endswith((" ", ".")) or p.startswith(" ") for p in rel.parts)):
            raise ValueError("Parallel scope must be canonical project-relative paths")
        keys.append(tuple(p.casefold() for p in rel.parts))
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate or case-aliased parallel paths")
    return keys


def scope(plan):
    flag = plan.get("parallel_safe", False)
    if type(flag) is not bool:
        raise ValueError("parallel_safe must be boolean")
    if not flag:
        return None
    if "read_paths" not in plan or "write_paths" not in plan:
        raise ValueError("Parallel tasks need explicit read and write paths")
    reads, writes = path_keys(plan["read_paths"]), path_keys(plan["write_paths"])
    if not reads and not writes:
        raise ValueError("Parallel tasks need a nonempty declared access scope")
    return reads, writes


def contract_scope(plan, phase):
    """Return the original approved declarations for a native packet."""
    if phase != "owner" or scope(plan) is None:
        return None
    return {"read_paths": plan["read_paths"], "write_paths": plan["write_paths"]}


def overlaps(a, b):
    n = min(len(a), len(b))
    return a[:n] == b[:n]


def slot(task, phase):
    if phase not in ("owner", "review"):
        raise ValueError("Invalid parallel phase")
    role = task["plan"]["owner" if phase == "owner" else "reviewer"]
    if not role:
        raise ValueError("Missing role")
    return {"task_id": task["id"], "role": role, "phase": phase,
            "scope": scope(task["plan"]) if phase == "owner" else None}


def conflict(a, b):
    if a["task_id"] == b["task_id"]:
        return "same-task"
    if a["scope"] is None or b["scope"] is None:
        return "exclusive-or-undeclared-scope"
    if a["role"] == b["role"]:
        return "specialist-busy"
    ar, aw = a["scope"]
    br, bw = b["scope"]
    if any(overlaps(x, y) for x in aw for y in br + bw) or any(overlaps(x, y) for x in bw for y in ar):
        return "read-write-or-write-write-conflict"
    return None


def active_slots(vault, project, rows):
    active = []
    for row in rows:
        if row["status"] != "reserved":
            continue
        task = read(task_path(vault, project, row["task_id"]))
        expected = "in_progress" if row["phase"] == "owner" else "submitted"
        if task["status"] != expected or blockers(vault, project, task):
            raise ValueError("Outstanding reservation has stale task state; reconcile before dispatch")
        item = slot(task, row["phase"])
        if item["role"] != row["role"]:
            raise ValueError("Outstanding reservation role changed")
        active.append(item)
    return active


def admission(vault, project, rows, task, phase):
    active = active_slots(vault, project, rows)
    if len(active) >= MAX_ACTIVE:
        raise ValueError("Parallel capacity reached")
    candidate = slot(task, phase)
    for other in active:
        reason = conflict(candidate, other)
        if reason:
            raise ValueError("Concurrent reservation refused: " + reason)
    return candidate


def preview(vault, project, limit=4):
    from tools.studio_budget import state, evaluate
    from tools.studio_memory import required_sources
    if type(limit) is not int or not 1 <= limit <= MAX_ACTIVE:
        raise ValueError("Parallel limit must be 1..4")
    directory = task_path(vault, project, "TASK-" + "0"*32).parent
    paths = []
    for path in directory.glob("TASK-*.md"):
        paths.append(path)
        if len(paths) > MAX_TASKS:
            raise ValueError("Task scan limit exceeded")
    tasks = [read(task_path(vault, project, p.stem)) for p in sorted(paths)]
    policy, rows = state(vault, project)
    active = active_slots(vault, project, rows)
    selected, deferred, simulated = [], [], list(rows)
    # Prioritize submitted review, then task priority, then stable ID.
    candidates = sorted((t for t in tasks if t["status"] in ("approved", "in_progress", "submitted")),
                        key=lambda t: (t["status"] != "submitted", -scheduling(t["plan"])[0], t["id"]))
    for task in candidates:
        phase = "review" if task["status"] == "submitted" else "owner"
        if phase == "review" and task["plan"]["reviewer"] is None:
            continue
        item = slot(task, phase)
        entry = {"task_id": task["id"], "task_sha256": digest(task), "phase": phase,
                 "role": item["role"], "priority": scheduling(task["plan"])[0]}
        reasons = []
        if blockers(vault, project, task):
            reasons.append("unfinished-dependency")
        try:
            required_sources(directory.parent, task["plan"])
        except ValueError:
            reasons.append("required-memory-reconciliation")
        if task["status"] == "approved":
            reasons.append("requires-explicit-start")
        if len(active) + len(selected) >= limit:
            reasons.append("parallel-capacity")
        for other in active + [s["slot"] for s in selected]:
            reason = conflict(item, other)
            if reason and reason not in reasons:
                reasons.append(reason)
        budget = evaluate(policy, simulated, task["id"], phase, item["role"], task["plan"]["reviewer"] is not None)
        if budget["status"] != "candidate":
            reasons.extend(budget.get("reasons", ["budget-unconfigured"]))
        if reasons:
            deferred.append({**entry, "reasons": list(dict.fromkeys(reasons))})
            continue
        tokens = budget["reservation_tokens"]
        selected.append({**entry, "reservation_tokens": tokens, "slot": item})
        simulated.append({"task_id": task["id"], "phase": phase, "role": item["role"],
                          "status": "reserved", "total_tokens": None, "reserved_tokens": tokens})
    return {"status": "proposal", "active_count": len(active),
            "active": [{k: s[k] for k in ("task_id", "phase", "role")} for s in active],
            "candidates": [{k: v for k, v in s.items() if k != "slot"} for s in selected],
            "deferred_count": len(deferred), "deferred": deferred[:20],
            "proposed_reservation_tokens": sum(s["reservation_tokens"] for s in selected),
            "authorization": "none",
            "limitations": "Greedy advisory scheduling of started tasks; declared scopes only. No native launch, file locks, host quota, actual token measurement or automatic task transitions."}


def main():
    from tools.studio_budget import load, reserve_many
    from pathlib import Path
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault", required=True)
    p.add_argument("--project", required=True)
    sub = p.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("preview")
    plan.add_argument("--limit", type=int, default=4)
    batch = sub.add_parser("reserve")
    batch.add_argument("--packet", action="append", type=Path, required=True)
    a = p.parse_args()
    try:
        if a.command == "preview":
            result = preview(a.vault, a.project, a.limit)
        else:
            if not 1 <= len(a.packet) <= MAX_ACTIVE:
                raise ValueError("Expected 1..4 packets")
            result = reserve_many(a.vault, a.project, [load(path) for path in a.packet])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.exit(2, "Parallel operation refused: %s\n" % exc)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
