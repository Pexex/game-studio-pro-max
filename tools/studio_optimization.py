"""Reviewed, task-level observational optimization. No automatic policy edits."""
import argparse
import json
import os
from pathlib import Path
import re
from statistics import median
import tempfile

from tools.studio_budget import state, locked, load, charge, integer
from tools.studio_checkpoint import digest
from tools.studio_dispatch import inspect_payload
from tools.studio_tasks import read, task_path, now
from tools.studio_native_catalog import read_json

MAX_RECORDS = 250
MAX_BYTES = 1048576
MIN_SAMPLE = 5
GROUP = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
TASK = re.compile(r"TASK-[0-9a-f]{32}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
IDENT = re.compile(r"[A-Za-z0-9_.:/-]{1,100}\Z")
HOSTS = ("codex", "claude", "antigravity")
ROW_KEYS = {"task_id", "task_sha256", "group", "cohort", "variant", "quality", "note",
            "evidence", "actor", "at", "attempt_ids", "attempts", "reported_tokens",
            "accounted_tokens", "unknown_attempts", "failed_attempts", "context_chars",
            "eligible", "exclusions"}
COHORT_KEYS = {"host", "owner", "reviewer", "operation", "complexity", "risk",
               "profile", "review_pair", "review_profile", "review_routing_sha256",
               "acceptance_sha256", "skill_set_sha256",
               "cross_domain", "uncertain"}


def validate_group(value):
    if not isinstance(value, str) or len(value) > 64 or not GROUP.fullmatch(value):
        raise ValueError("Evaluation group must be a stable slug")
    return value


def text(value, maximum):
    return isinstance(value, str) and 0 < len(value.strip()) <= len(value) <= maximum


def registry(vault, project):
    root = task_path(vault, project, "TASK-" + "0"*32).parent.parent
    if not root.is_dir():
        raise ValueError("Project must exist")
    directory = root / ".studio-optimization"
    path = directory / "observations.json"
    if directory.is_symlink() or path.is_symlink():
        raise ValueError("Optimization registry cannot use symlinks")
    return path


def valid_pair(value):
    return isinstance(value, list) and len(value) == 2 and all(
        isinstance(x, str) and IDENT.fullmatch(x) for x in value)


def valid_cohort(value):
    return (isinstance(value, dict) and set(value) == COHORT_KEYS
            and value["host"] in HOSTS and value["operation"] in ("design", "implement", "summarize")
            and value["complexity"] in ("routine", "standard", "complex", "critical")
            and value["risk"] in ("low", "medium", "high", "critical")
            and all(value[k] in ("T1", "T2", "T3", "T4") for k in ("profile", "review_profile"))
            and all(text(value[k], 64) for k in ("owner", "reviewer"))
            and value["owner"] != value["reviewer"]
            and valid_pair(value["review_pair"])
            and all(isinstance(value[k], str) and SHA.fullmatch(value[k])
                    for k in ("acceptance_sha256", "skill_set_sha256", "review_routing_sha256"))
            and all(type(value[k]) is bool for k in ("cross_domain", "uncertain")))


def validate_records(data):
    if (not isinstance(data, dict) or set(data) != {"schema_version", "records"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or not isinstance(data["records"], list) or len(data["records"]) > MAX_RECORDS):
        raise ValueError("Invalid optimization registry")
    seen = set()
    for row in data["records"]:
        if (not isinstance(row, dict) or set(row) != ROW_KEYS
                or not isinstance(row["task_id"], str) or not TASK.fullmatch(row["task_id"])
                or row["task_id"] in seen or not isinstance(row["task_sha256"], str)
                or not SHA.fullmatch(row["task_sha256"]) or row["actor"] != "executive-producer"
                or not text(row["at"], 64) or not text(row["note"], 500)
                or not integer(row["quality"], 1, 5)
                or not isinstance(row["evidence"], list) or not 1 <= len(row["evidence"]) <= 5
                or any(not text(x, 300) for x in row["evidence"])
                or not integer(row["attempts"], 1, 6)
                or not isinstance(row["attempt_ids"], list) or len(row["attempt_ids"]) != row["attempts"]
                or any(not isinstance(x, str) or not re.fullmatch(r"DSP-[0-9a-f]{64}", x) for x in row["attempt_ids"])
                or len(set(row["attempt_ids"])) != row["attempts"]
                or any(not integer(row[k], 0, 6*10**9) for k in ("reported_tokens", "accounted_tokens", "context_chars"))
                or row["reported_tokens"] > row["accounted_tokens"]
                or any(not integer(row[k], 0, row["attempts"]) for k in ("unknown_attempts", "failed_attempts"))
                or type(row["eligible"]) is not bool or not isinstance(row["exclusions"], list)
                or any(not text(x, 100) for x in row["exclusions"])
                or row["eligible"] != (not row["exclusions"])):
            raise ValueError("Invalid optimization observation")
        validate_group(row["group"])
        if row["eligible"] and (not valid_cohort(row["cohort"]) or not valid_pair(row["variant"])
                                or row["unknown_attempts"] or row["quality"] < 4):
            raise ValueError("Ineligible observation marked comparable")
        if not row["eligible"] and (row["cohort"] is not None or row["variant"] is not None):
            raise ValueError("Excluded observation cannot be compared")
        seen.add(row["task_id"])
    return data["records"]


def records(path):
    return validate_records(load(path)) if path.exists() else []


def save(path, rows):
    data = {"schema_version": 1, "records": rows}
    validate_records(data)
    raw = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(raw) > MAX_BYTES:
        raise ValueError("Optimization registry capacity exceeded")
    path.parent.mkdir(exist_ok=True)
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


def historical_task(task, contract):
    """Match an immutable task plan and an actual recorded lifecycle prefix."""
    status = {"create": "proposed", "approve": "approved", "start": "in_progress",
              "submit": "submitted", "accept": "reviewed", "reject": "in_progress",
              "close": "done", "cancel": "cancelled"}
    expected = "in_progress" if contract["phase"] == "owner" else "submitted"
    for i, event in enumerate(task["events"], 1):
        if status.get(event["action"]) != expected:
            continue
        candidate = dict(task, status=expected, events=task["events"][:i])
        if digest(candidate) == contract["task_sha256"]:
            return i
    raise ValueError("Packet does not match historical task state")


def attempt_metadata(task, row, entry):
    if not isinstance(entry, dict) or set(entry) != {"packet", "result"}:
        raise ValueError("Expected packet and result (null if unavailable)")
    packet, result = entry["packet"], entry["result"]
    c = packet["contract"]
    if (packet["status"] != "awaiting-native-confirmation" or packet["authorization"] != "none"
            or packet["dispatch_id"] != row["dispatch_id"] or packet["dispatch_id"] != "DSP-" + digest(c)
            or c["context_sha256"] != digest(packet["context"])
            or c["project"] != task["project"] or c["task_id"] != task["id"]
            or any(c[k] != row[k] for k in ("phase", "role", "model", "effort"))
            or c["budget"]["reservation_tokens"] != row["reserved_tokens"]
            or c["phase"] not in ("owner", "review") or c["host"] not in HOSTS):
        raise ValueError("Packet does not match recorded attempt")
    prefix = historical_task(task, c)
    context = packet["context"]
    chars = context["context_chars"]
    if not integer(chars, 1, 16000) or chars != len(context["context"]) or chars != c["context_chars"]:
        raise ValueError("Invalid context measurement")
    issues = []
    if result is None:
        issues.append("missing-result")
    else:
        checked = inspect_payload(packet, result)
        if result["usage"]["total_tokens"] != row["total_tokens"]:
            raise ValueError("Result usage differs from settled ledger")
        if any(result[k] != c[expected] for k, expected in
               (("actual_model", "model"), ("actual_effort", "effort"))):
            issues.append("unobserved-or-mismatched-settings")
        if row["status"] == "completed" and checked["status"] != "candidate-for-human-review":
            issues.append("completion-not-reconciled")
    routing = c.get("routing_inputs")
    if not isinstance(routing, dict) or set(routing) != {"complexity", "risk", "failures", "cross_domain", "uncertain"}:
        issues.append("routing-dimensions-unavailable")
        routing = {}
    skills = sorted((m["key"], m["sha256"]) for m in context["manifest"]
                    if m["status"] == "included" and m["key"].startswith("studio:.agents/skills/"))
    return {"phase": c["phase"], "host": c["host"], "pair": [c["model"], c["effort"]],
            "profile": c["profile"], "operation": c["operation"], "routing": routing,
            "skills": skills, "chars": chars, "prefix": prefix, "issues": issues,
            "status": row["status"]}


def observation(task, attempts, entries, quality, note, evidence):
    group = validate_group(task["plan"].get("evaluation_group"))
    if (task["status"] != "done" or not task["plan"]["reviewer"]
            or not integer(quality, 1, 5) or not text(note, 500)
            or not isinstance(evidence, list) or not 1 <= len(evidence) <= 5
            or any(not text(x, 300) for x in evidence)):
        raise ValueError("Closed independently reviewed task and explicit quality evidence required")
    if not 1 <= len(attempts) <= 6 or any(r["status"] == "reserved" for r in attempts):
        raise ValueError("Settle all attempts first (maximum six)")
    if not isinstance(entries, list) or len(entries) != len(attempts):
        raise ValueError("Supply all attempt packets, including failed and abandoned")
    by_id = {e["packet"]["dispatch_id"]: e for e in entries}
    if set(by_id) != {r["dispatch_id"] for r in attempts}:
        raise ValueError("Attempt bundle must exactly match task ledger")
    meta = [attempt_metadata(task, r, by_id[r["dispatch_id"]]) for r in attempts]
    owners = [m for m in meta if m["phase"] == "owner"]
    reviews = [m for m in meta if m["phase"] == "review"]
    exclusions = {issue for m in meta for issue in m["issues"]}
    unknown = sum(r["total_tokens"] is None for r in attempts)
    failed = sum(r["status"] != "completed" for r in attempts)
    if unknown:
        exclusions.add("unknown-usage")
    if quality < 4:
        exclusions.add("quality-below-threshold")
    if not owners or not reviews:
        exclusions.add("missing-owner-or-review-attempt")
    for phase in (owners, reviews):
        if phase and phase[-1]["status"] != "completed":
            exclusions.add("last-phase-attempt-not-completed")
        if phase and any((m["pair"], m["profile"], m["operation"], m["skills"],
                          {k: v for k, v in m["routing"].items() if k != "failures"}) !=
                         (phase[0]["pair"], phase[0]["profile"], phase[0]["operation"], phase[0]["skills"],
                          {k: v for k, v in phase[0]["routing"].items() if k != "failures"}) for m in phase):
            exclusions.add("mixed-phase-configuration")
    if len({m["host"] for m in meta}) != 1:
        exclusions.add("mixed-host")
    # Final completed owner and reviewer must correspond to the last successful lifecycle cycle.
    if owners and reviews:
        events = task["events"]
        last_submit = max((i for i, e in enumerate(events) if e["action"] == "submit"), default=-1)
        last_accept = max((i for i, e in enumerate(events) if e["action"] == "accept"), default=-1)
        if owners[-1]["prefix"] != last_submit or reviews[-1]["prefix"] != last_accept:
            exclusions.add("final-delivery-not-bound")
    cohort = variant = None
    if not exclusions:
        a, b = owners[0], reviews[0]
        cohort = {"host": a["host"], "owner": task["plan"]["owner"], "reviewer": task["plan"]["reviewer"],
                  "operation": a["operation"], "complexity": a["routing"]["complexity"], "risk": a["routing"]["risk"],
                  "profile": a["profile"], "review_pair": b["pair"], "review_profile": b["profile"],
                  "review_routing_sha256": digest({k: v for k, v in b["routing"].items() if k != "failures"}),
                  "acceptance_sha256": digest(task["plan"]["acceptance"]),
                  "skill_set_sha256": digest([a["skills"], b["skills"]]),
                  "cross_domain": a["routing"]["cross_domain"], "uncertain": a["routing"]["uncertain"]}
        variant = a["pair"]
        if not valid_cohort(cohort) or not valid_pair(variant):
            raise ValueError("Invalid comparison dimensions")
    return {"task_id": task["id"], "task_sha256": digest(task), "group": group,
            "cohort": cohort, "variant": variant, "quality": quality, "note": note,
            "evidence": evidence, "actor": "executive-producer", "at": now(),
            "attempt_ids": [r["dispatch_id"] for r in attempts], "attempts": len(attempts),
            "reported_tokens": sum(r["total_tokens"] or 0 for r in attempts),
            "accounted_tokens": sum(charge(r) for r in attempts), "unknown_attempts": unknown,
            "failed_attempts": failed, "context_chars": sum(m["chars"] for m in meta),
            "eligible": not exclusions, "exclusions": sorted(exclusions)}


def record(vault, project, task_id, entries, *, actor, quality, note, evidence):
    if actor != "executive-producer":
        raise ValueError("Explicit producer evaluation required")
    path = registry(vault, project)
    # Serialize with the budget ledger. No task mutation, no automatic policy update.
    with locked(vault, project):
        _, ledger = state(vault, project)
        task = read(task_path(vault, project, task_id))
        rows = records(path)
        if any(r["task_id"] == task_id for r in rows):
            raise ValueError("Task already evaluated")
        row = observation(task, [r for r in ledger if r["task_id"] == task_id],
                          entries, quality, note, evidence)
        save(path, rows + [row])
    return row


def metrics(rows):
    return {"tasks": len(rows), "median_total_tokens": median(r["reported_tokens"] for r in rows),
            "median_context_chars": median(r["context_chars"] for r in rows),
            "median_quality": median(r["quality"] for r in rows),
            "retry_rate": sum(r["attempts"] > 2 or r["failed_attempts"] > 0 for r in rows) / len(rows)}


def report(vault, project, group):
    validate_group(group)
    _, ledger = state(vault, project)
    all_rows = records(registry(vault, project))
    rows = [r for r in all_rows if r["group"] == group]
    ledger_tasks = {r["task_id"] for r in ledger}
    directory = task_path(vault, project, "TASK-" + "0"*32).parent
    task_ids = set(ledger_tasks)
    for path in directory.glob("TASK-*.md"):
        task_ids.add(path.stem)
        if len(task_ids) > 1000:
            raise ValueError("Evaluation task scan limit exceeded")
    coverage = {"tracked_tasks": 0, "evaluated_tasks": 0, "unreviewed_or_unrecorded": 0,
                "stale_observations": 0, "excluded_observations": 0}
    groups, exclusions = {}, {}
    for task_id in sorted(task_ids):
        task = read(task_path(vault, project, task_id))
        if task["plan"].get("evaluation_group") != group or (
                task_id not in ledger_tasks and task["status"] in ("proposed", "approved", "cancelled")):
            continue
        coverage["tracked_tasks"] += 1
        row = next((r for r in rows if r["task_id"] == task_id), None)
        if row is None:
            coverage["unreviewed_or_unrecorded"] += 1
            continue
        coverage["evaluated_tasks"] += 1
        current = [r for r in ledger if r["task_id"] == task_id]
        if (digest(task) != row["task_sha256"] or [r["dispatch_id"] for r in current] != row["attempt_ids"]
                or any(r["status"] == "reserved" for r in current)
                or sum(r["total_tokens"] or 0 for r in current) != row["reported_tokens"]
                or sum(charge(r) for r in current) != row["accounted_tokens"]
                or sum(r["total_tokens"] is None for r in current) != row["unknown_attempts"]
                or sum(r["status"] != "completed" for r in current) != row["failed_attempts"]):
            coverage["stale_observations"] += 1
            continue
        if not row["eligible"]:
            coverage["excluded_observations"] += 1
            for reason in row["exclusions"]:
                exclusions[reason] = exclusions.get(reason, 0) + 1
            continue
        key = digest(row["cohort"])
        groups.setdefault(key, {}).setdefault(tuple(row["variant"]), []).append(row)
    comparisons, candidates = [], []
    for key, variants in sorted(groups.items()):
        stats = [{"model": pair[0], "effort": pair[1], **metrics(sample)}
                 for pair, sample in sorted(variants.items())]
        comparisons.append({"cohort_sha256": key, "dimensions": next(iter(variants.values()))[0]["cohort"],
                            "variant_count": len(stats), "variants": stats[:10]})
        # Do not recommend a pilot from an incomplete or quality-filtered cohort.
        if any(coverage[k] for k in ("unreviewed_or_unrecorded", "stale_observations", "excluded_observations")):
            continue
        for a in stats:
            for b in stats:
                if (a is not b and min(a["tasks"], b["tasks"]) >= MIN_SAMPLE
                        and b["median_total_tokens"] > 0
                        and a["median_total_tokens"] <= 0.8*b["median_total_tokens"]
                        and a["median_quality"] >= b["median_quality"] and a["retry_rate"] <= b["retry_rate"]):
                    candidates.append({"cohort_sha256": key, "candidate": [a["model"], a["effort"]],
                                       "comparison": [b["model"], b["effort"]],
                                       "median_reduction_percent": round(100*(1-a["median_total_tokens"]/b["median_total_tokens"]), 1),
                                       "action": "propose-controlled-pilot-only"})
    return {"group": group, "coverage": coverage, "exclusions": exclusions,
            "cohort_count": len(comparisons), "comparisons": comparisons[:5],
            "pilot_candidate_count": len(candidates), "pilot_candidates": candidates[:5],
            "authorization": "none", "policy_changed": False,
            "limitations": "Observational, operator-reviewed evidence only; not causal, not verified host telemetry. No automatic downgrade, skill removal, context truncation, concurrency or budget change. Untracked work may be missing."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault", required=True)
    p.add_argument("--project", required=True)
    sub = p.add_subparsers(dest="command", required=True)
    add = sub.add_parser("record")
    add.add_argument("--task", required=True)
    add.add_argument("--bundle", type=Path, required=True)
    add.add_argument("--actor", required=True)
    add.add_argument("--quality", type=int, required=True)
    add.add_argument("--note", required=True)
    add.add_argument("--evidence", action="append", required=True)
    show = sub.add_parser("report")
    show.add_argument("--group", required=True)
    a = p.parse_args()
    try:
        if a.command == "record":
            result = record(a.vault, a.project, a.task, read_json(a.bundle), actor=a.actor,
                            quality=a.quality, note=a.note, evidence=a.evidence)
        else:
            result = report(a.vault, a.project, a.group)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.exit(2, "Optimization operation refused: %s\n" % exc)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
