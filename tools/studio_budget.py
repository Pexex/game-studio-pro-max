"""Local opt-in token accounting and admission proposals. No inference or billing.

The operator explicitly reserves and settles attempts through the CLI. A read-only
MCP preview never reserves capacity. Reported usage is not independently verified.
"""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import tempfile

from tools.studio_checkpoint import digest
from tools.studio_tasks import read, task_path, blockers, now

MAX_BYTES = 1048576
MAX_ROWS = 1000
MAX_TOKENS = 10**9
POLICY_KEYS = {"schema_version", "project_tokens", "task_tokens", "role_tokens",
               "owner_attempt_tokens", "review_attempt_tokens",
               "project_review_reserve", "task_review_reserve", "max_attempts_per_phase"}
ROW_KEYS = {"dispatch_id", "task_id", "phase", "role", "model", "effort",
            "reserved_tokens", "status", "total_tokens", "created", "settled"}
OUTCOMES = ("completed", "failed", "abandoned")
AMENDMENT_KEYS = {"original_row_sha256", "source_sha256", "thread_sha256",
                  "evidence_sha256", "preview_sha256", "usage", "approval_ref", "reconciled_at"}
USAGE_KEYS = {"input_tokens", "cached_input_tokens", "output_tokens", "reasoning_tokens", "total_tokens"}
HEX = re.compile(r"[0-9a-f]{64}\Z")
APPROVAL_REF = re.compile(r"[A-Za-z0-9_.:-]{1,128}\Z")


def validate_amendment(row):
    amendment = row["reconciliation"]
    if (not isinstance(amendment, dict) or set(amendment) not in (AMENDMENT_KEYS, AMENDMENT_KEYS | {"interval"})
            or any(not isinstance(amendment[k], str) or not HEX.fullmatch(amendment[k])
                   for k in AMENDMENT_KEYS if k.endswith("_sha256"))
            or not isinstance(amendment["approval_ref"], str)
            or not APPROVAL_REF.fullmatch(amendment["approval_ref"])
            or not isinstance(amendment["reconciled_at"], str)
            or not 1 <= len(amendment["reconciled_at"]) <= 100):
        raise ValueError("Invalid reconciliation record")
    usage = amendment["usage"]
    if (not isinstance(usage, dict) or set(usage) != USAGE_KEYS
            or any(not integer(v) for v in usage.values())
            or usage["total_tokens"] != usage["input_tokens"] + usage["output_tokens"]
            or usage["cached_input_tokens"] > usage["input_tokens"]
            or usage["reasoning_tokens"] > usage["output_tokens"]
            or row["status"] not in OUTCOMES
            or row["total_tokens"] != usage["total_tokens"]):
        raise ValueError("Inconsistent reconciled usage")
    original = {k: row[k] for k in ROW_KEYS}
    original["total_tokens"] = None
    if digest(original) != amendment["original_row_sha256"]:
        raise ValueError("Original attempt digest mismatch")
    if "interval" in amendment:
        from tools.studio_session_accounting import validate_interval
        if row["phase"] != "owner":
            raise ValueError("Session intervals apply to owner attempts only")
        validate_interval(amendment["interval"], usage)
    return amendment



def integer(value, low=0, high=MAX_TOKENS):
    return type(value) is int and low <= value <= high


def identifier(value, prefix, length):
    return isinstance(value, str) and re.fullmatch(prefix + r"[0-9a-f]{" + str(length) + "}", value) is not None


def paths(vault, project):
    root = task_path(vault, project, "TASK-" + "0"*32).parent.parent
    if not root.is_dir():
        raise ValueError("Project must exist")
    directory = root / ".studio-budget"
    policy, ledger, lock = (directory / name for name in ("policy.json", "ledger.json", "ledger.lock"))
    for path in (directory, policy, ledger, lock):
        if path.is_symlink():
            raise ValueError("Budget paths must not be symlinks")
    return directory, policy, ledger, lock


def load(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Budget file exceeds size limit")
    return json.loads(raw.decode("utf-8"))


def validate_policy(policy):
    if not isinstance(policy, dict) or set(policy) != POLICY_KEYS or type(policy["schema_version"]) is not int or policy["schema_version"] != 1:
        raise ValueError("Invalid budget policy schema")
    for key in ("project_tokens", "task_tokens", "role_tokens", "owner_attempt_tokens", "review_attempt_tokens"):
        if not integer(policy[key], 1):
            raise ValueError("Invalid positive token allowance")
    for key in ("project_review_reserve", "task_review_reserve"):
        if not integer(policy[key]):
            raise ValueError("Invalid review reserve")
    if not integer(policy["max_attempts_per_phase"], 1, 3):
        raise ValueError("Attempt limit must be 1..3")
    if (policy["project_review_reserve"] >= policy["project_tokens"]
            or policy["task_review_reserve"] >= policy["task_tokens"]
            or max(policy["owner_attempt_tokens"], policy["review_attempt_tokens"]) >
            min(policy["project_tokens"], policy["task_tokens"], policy["role_tokens"])):
        raise ValueError("Inconsistent budget allowances")
    return policy


def validate_ledger(data):
    if not isinstance(data, dict) or set(data) != {"schema_version", "attempts"} or type(data["schema_version"]) is not int or data["schema_version"] not in (1, 2, 3):
        raise ValueError("Invalid budget ledger schema")
    rows = data["attempts"]
    if not isinstance(rows, list) or len(rows) > MAX_ROWS:
        raise ValueError("Invalid budget ledger length")
    seen = set()
    evidence_seen, sources_seen, amendments = set(), set(), []
    for row in rows:
        if (not isinstance(row, dict) or (set(row) != ROW_KEYS and not (
                data["schema_version"] in (2, 3) and set(row) == ROW_KEYS | {"reconciliation"}))
                or not identifier(row["dispatch_id"], "DSP-", 64)
                or not identifier(row["task_id"], "TASK-", 32)
                or row["phase"] not in ("owner", "review")
                or not isinstance(row["role"], str) or not re.fullmatch(r"[a-z0-9-]{1,64}", row["role"])
                or any(not isinstance(row[k], str) or not 1 <= len(row[k]) <= 100 for k in ("model", "effort", "created"))
                or not integer(row["reserved_tokens"], 1)
                or row["status"] not in ("reserved", *OUTCOMES)
                or (row["total_tokens"] is not None and not integer(row["total_tokens"]))
                or row["dispatch_id"] in seen):
            raise ValueError("Invalid or duplicate budget attempt")
        if row["status"] == "reserved":
            if row["total_tokens"] is not None or row["settled"] is not None:
                raise ValueError("Unsettled attempt cannot have usage")
        elif not isinstance(row["settled"], str) or not 1 <= len(row["settled"]) <= 100:
            raise ValueError("Settled attempt requires timestamp")
        if "reconciliation" in row:
            amendment = validate_amendment(row)
            if "interval" in amendment and data["schema_version"] != 3:
                raise ValueError("Session interval requires ledger schema 3")
            amendments.append(amendment)
            for key, used in (("evidence_sha256", evidence_seen), ("source_sha256", sources_seen)):
                if amendment[key] in used:
                    raise ValueError("Duplicate reconciliation attribution")
                used.add(amendment[key])
        seen.add(row["dispatch_id"])
    from tools.studio_session_accounting import validate_attribution
    validate_attribution(amendments)
    return rows


def state(vault, project):
    directory, policy_path, ledger_path, _ = paths(vault, project)
    if not policy_path.exists():
        if directory.exists():
            raise ValueError("Budget directory exists but policy is missing; restore it")
        return None, []
    from tools.studio_policy_governance import active_policy
    policy = active_policy(load(policy_path))
    rows = validate_ledger(load(ledger_path)) if ledger_path.exists() else []
    return policy, rows


def charge(row):
    # Unknown or in-flight usage holds the entire allowance; never count as zero.
    return row["reserved_tokens"] if row["total_tokens"] is None else row["total_tokens"]


def totals(rows):
    return {"accounted_tokens": sum(charge(r) for r in rows),
            "reported_tokens": sum(r["total_tokens"] for r in rows if r["total_tokens"] is not None),
            "held_tokens": sum(charge(r) for r in rows if r["total_tokens"] is None),
            "pending_attempts": sum(r["status"] == "reserved" for r in rows),
            "unknown_settled_attempts": sum(r["status"] != "reserved" and r["total_tokens"] is None for r in rows),
            "attempts": len(rows)}


def evaluate(policy, rows, task_id, phase, role, has_reviewer):
    if policy is None:
        return {"enabled": False, "status": "unconfigured", "authorization": "none"}
    task_rows = [r for r in rows if r["task_id"] == task_id]
    phase_rows = [r for r in task_rows if r["phase"] == phase]
    role_rows = [r for r in rows if r["role"] == role]
    allocation = policy[phase + "_attempt_tokens"]
    limits = {"project": policy["project_tokens"], "task": policy["task_tokens"], "role": policy["role_tokens"]}
    if phase == "owner":
        limits["project"] -= policy["project_review_reserve"]
        if has_reviewer:
            limits["task"] -= policy["task_review_reserve"]
    used = {"project": totals(rows)["accounted_tokens"],
            "task": totals(task_rows)["accounted_tokens"],
            "role": totals(role_rows)["accounted_tokens"]}
    remaining = {k: limits[k] - used[k] for k in limits}
    reasons = []
    if len(rows) >= MAX_ROWS:
        reasons.append("ledger-capacity")
    if any(r["status"] == "reserved" for r in task_rows):
        reasons.append("unsettled-task-attempt")
    if len(phase_rows) >= policy["max_attempts_per_phase"]:
        reasons.append("attempt-limit")
    for key in remaining:
        if remaining[key] < allocation:
            reasons.append(key + "-budget")
    return {"enabled": True, "status": "blocked" if reasons else "candidate",
            "reasons": reasons, "policy_sha256": digest(policy),
            "attempt_number": len(phase_rows) + 1,
            "prior_failures": sum(r["status"] in ("failed", "abandoned") for r in phase_rows),
            "reservation_tokens": allocation, "remaining_before": remaining,
            "authorization": "none", "reservation_created": False}


def preview(vault, project, task, phase, role):
    policy, rows = state(vault, project)
    return evaluate(policy, rows, task["id"], phase, role, task["plan"]["reviewer"] is not None)


def report(vault, project, task_id=None):
    policy, rows = state(vault, project)
    if task_id is not None:
        read(task_path(vault, project, task_id))
        rows = [r for r in rows if r["task_id"] == task_id]
    from tools.studio_policy_governance import governance_summary
    _, policy_path, _, _ = paths(vault, project)
    governance = governance_summary(load(policy_path)) if policy is not None else {"status": "unconfigured"}
    return {"enabled": policy is not None, "task_id": task_id, "policy": policy,
            "policy_governance": governance,
            "totals": totals(rows), "by_role": {role: totals([r for r in rows if r["role"] == role])
                                               for role in sorted({r["role"] for r in rows})},
            "authorization": "none",
            "limitations": "Operator-reported totals only. Held allowances are not measured tokens. No host quota, cost, hard generation cap or external usage verification."}


@contextmanager
def locked(vault, project):
    directory, policy, ledger, lock = paths(vault, project)
    if not policy.is_file():
        raise ValueError("Configure local budget policy first")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.close(fd)
        yield ledger
    finally:
        lock.unlink()


def save(path, rows):
    version = (3 if any("interval" in r.get("reconciliation", {}) for r in rows)
               else 2 if any("reconciliation" in r for r in rows) else 1)
    data = {"schema_version": version, "attempts": rows}
    validate_ledger(data)
    raw = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(raw) > MAX_BYTES:
        raise ValueError("Budget ledger capacity exceeded")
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


def reservation_row(vault, project, packet, policy, rows):
    from tools.studio_parallel import admission, contract_scope
    from tools.studio_memory import required_sources
    import hashlib

    contract = packet["contract"]
    dispatch_id = packet["dispatch_id"]
    if (packet["status"] != "awaiting-native-confirmation"
            or dispatch_id != "DSP-" + digest(contract)
            or contract["project"] != project or packet["authorization"] != "none"
            or contract["context_sha256"] != digest(packet["context"])):
        raise ValueError("Inconsistent dispatch packet")
    from tools.studio_context_governor import require_context
    require_context(packet)
    path = task_path(vault, project, contract["task_id"])
    task = read(path)
    phase, role = contract["phase"], contract["role"]
    if (phase not in ("owner", "review") or role != task["plan"][phase if phase == "owner" else "reviewer"]
            or task["status"] != ("in_progress" if phase == "owner" else "submitted")
            or digest(task) != contract["task_sha256"] or blockers(vault, project, task)):
        raise ValueError("Task changed or phase is not eligible")
    declared = contract_scope(task["plan"], phase)
    if contract.get("parallel_scope") != declared:
        raise ValueError("Parallel scope changed; prepare a fresh packet")
    if declared is not None:
        allowed = contract.get("write_paths", [])
        if not isinstance(allowed, list) or not set(allowed) <= set(declared["write_paths"]):
            raise ValueError("Packet exceeds declared parallel write scope")
    memory = required_sources(path.parent.parent, task["plan"])
    included = {m["key"]: m["sha256"] for m in packet["context"]["manifest"]
                if m["status"] == "included" and m["required"]}
    if any(included.get("memory:" + key) != hashlib.sha256(body.encode("utf-8")).hexdigest()
           for key, body in memory.items()):
        raise ValueError("Reviewed memory changed; prepare a fresh packet")
    if any(r["dispatch_id"] == dispatch_id for r in rows):
        raise ValueError("Dispatch already recorded; never reserve twice")
    decision = evaluate(policy, rows, task["id"], phase, role, task["plan"]["reviewer"] is not None)
    if decision["status"] != "candidate" or contract.get("budget") != binding(decision):
        raise ValueError("Budget changed or blocked; prepare a fresh packet")
    admission(vault, project, rows, task, phase)
    return {"dispatch_id": dispatch_id, "task_id": task["id"], "phase": phase, "role": role,
            "model": contract["model"], "effort": contract["effort"],
            "reserved_tokens": decision["reservation_tokens"], "status": "reserved",
            "total_tokens": None, "created": now(), "settled": None}


def reserve_many(vault, project, packets, *, expected_ledger_sha256=None, expected_policy_sha256=None):
    from tools.studio_parallel import MAX_ACTIVE
    if not isinstance(packets, list) or not 1 <= len(packets) <= MAX_ACTIVE:
        raise ValueError("Expected 1..4 dispatch packets")
    if len({p["contract"]["host"] for p in packets}) != 1:
        raise ValueError("A batch must use the same native host")
    with locked(vault, project) as ledger:
        policy, rows = state(vault, project)
        if ((expected_ledger_sha256 is not None and digest(rows) != expected_ledger_sha256)
                or (expected_policy_sha256 is not None and digest(policy) != expected_policy_sha256)):
            raise ValueError("Confirmed wave budget snapshot changed; prepare a fresh wave")
        added = []
        for packet in packets:
            added.append(reservation_row(vault, project, packet, policy, rows + added))
        # One ledger write: any rejected member leaves the original ledger intact.
        save(ledger, rows + added)
    return {"status": "reserved", "attempts": added, "authorization": "none",
            "limitations": "Atomic local accounting only; no agent invocation or filesystem enforcement."}


def reserve(vault, project, packet):
    result = reserve_many(vault, project, [packet])
    return {"status": "reserved", "attempt": result["attempts"][0], "authorization": "none",
            "limitations": "Accounting reservation only; no permission or native invocation."}


def binding(decision):
    return {k: decision[k] for k in ("policy_sha256", "attempt_number", "reservation_tokens", "prior_failures")}


def settle(vault, project, dispatch_id, outcome, total_tokens=None):
    if not identifier(dispatch_id, "DSP-", 64) or outcome not in OUTCOMES or (total_tokens is not None and not integer(total_tokens)):
        raise ValueError("Invalid settlement")
    with locked(vault, project) as ledger:
        _, rows = state(vault, project)
        matches = [r for r in rows if r["dispatch_id"] == dispatch_id]
        if len(matches) != 1:
            raise ValueError("Unknown reservation")
        row = matches[0]
        if row["status"] != "reserved":
            raise ValueError("Already settled")
        row.update(status=outcome, total_tokens=total_tokens, settled=now())
        save(ledger, rows)
    return {"status": "settled", "attempt": row, "accounted_tokens": charge(row),
            "over_reservation": total_tokens is not None and total_tokens > row["reserved_tokens"],
            "authorization": "none",
            "limitations": "Operator-reported outcome and total; not task acceptance or verified native usage. Unknown total retains full allowance."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault", required=True)
    p.add_argument("--project", required=True)
    sub = p.add_subparsers(dest="command", required=True)
    summary = sub.add_parser("report")
    summary.add_argument("--task")
    admission = sub.add_parser("reserve")
    admission.add_argument("--packet", type=Path, required=True)
    done = sub.add_parser("settle")
    done.add_argument("--dispatch-id", required=True)
    done.add_argument("--outcome", choices=OUTCOMES, required=True)
    done.add_argument("--total-tokens", type=int)
    rec = sub.add_parser("reconcile", help="Preview or approve a settled unknown-usage correction")
    rec.add_argument("--input", type=Path, required=True, help="Selected private Codex telemetry export")
    rec.add_argument("--apply", action="store_true")
    rec.add_argument("--actor")
    rec.add_argument("--confirm-sha256")
    rec.add_argument("--approval-ref", help="Private reference to explicit producer approval")
    interval = sub.add_parser("session-reconcile", help="Correct unknown usage for a closed reused-session interval")
    interval.add_argument("--input", type=Path, required=True)
    interval.add_argument("--apply", action="store_true")
    interval.add_argument("--actor")
    interval.add_argument("--confirm-sha256")
    interval.add_argument("--approval-ref")
    gov = sub.add_parser("policy", help="Inspect or propose an approved policy change")
    gov.add_argument("--input", type=Path, help="Proposed plain schema-1 budget policy")
    gov.add_argument("--reason", help="Reason for adoption or change")
    gov.add_argument("--apply", action="store_true")
    gov.add_argument("--actor")
    gov.add_argument("--confirm-sha256")
    gov.add_argument("--approval-ref")
    a = p.parse_args()
    try:
        if a.command == "report":
            result = report(a.vault, a.project, a.task)
        elif a.command == "reserve":
            result = reserve(a.vault, a.project, load(a.packet))
        elif a.command == "settle":
            result = settle(a.vault, a.project, a.dispatch_id, a.outcome, a.total_tokens)
        elif a.command == "session-reconcile":
            from tools.studio_session_accounting import reconcile_interval
            result = reconcile_interval(a.vault, a.project, a.input, apply=a.apply, actor=a.actor,
                                        confirm_sha256=a.confirm_sha256, approval_ref=a.approval_ref)
        elif a.command == "policy":
            from tools.studio_policy_governance import change_policy, inspect_policy
            if a.input is None:
                if any(x is not None for x in (a.reason, a.actor, a.confirm_sha256, a.approval_ref)) or a.apply:
                    raise ValueError("Policy change arguments require --input")
                result = inspect_policy(a.vault, a.project)
            else:
                result = change_policy(a.vault, a.project, a.input, reason=a.reason,
                                       apply=a.apply, actor=a.actor, confirm_sha256=a.confirm_sha256,
                                       approval_ref=a.approval_ref)
        else:
            from tools.studio_reconciliation import reconcile
            result = reconcile(a.vault, a.project, a.input, apply=a.apply, actor=a.actor,
                               confirm_sha256=a.confirm_sha256, approval_ref=a.approval_ref)
    except (OSError, ValueError, KeyError, TypeError, UnicodeError, RecursionError) as exc:
        p.exit(2, "Budget operation refused: %s\n" % exc)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
