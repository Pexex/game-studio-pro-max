"""Explicit correction of unknown usage for closed turns in a reused session.

No native transport, launch, reservation, task transition or session termination.
Scope and boundary attestations are supplied by the operator, not authenticated.
"""
from pathlib import Path

from tools.studio_budget import (APPROVAL_REF, HEX, charge, locked, save, state,
                                 totals, validate_ledger)
from tools.studio_checkpoint import digest
from tools.studio_tasks import now
from tools.studio_telemetry import analyze, delta, integer, IDENT, KEYS, read_export

MODES = ("direct", "virtual-specialist")


def validate_interval(interval, usage):
    if (not isinstance(interval, dict) or set(interval) != {
            "mode", "baseline", "final", "turn_sha256s", "disjoint_scope_confirmed"}
            or interval["mode"] not in MODES
            or interval["disjoint_scope_confirmed"] is not True
            or not isinstance(interval["turn_sha256s"], list)
            or not 1 <= len(interval["turn_sha256s"]) <= 2000
            or any(not isinstance(x, str) or not HEX.fullmatch(x)
                   for x in interval["turn_sha256s"])
            or len(set(interval["turn_sha256s"])) != len(interval["turn_sha256s"])):
        raise ValueError("Invalid session interval attribution")
    for counts in (interval["baseline"], interval["final"]):
        if (not isinstance(counts, dict) or set(counts) != set(KEYS)
                or any(not integer(v) for v in counts.values())
                or counts["cached_input_tokens"] > counts["input_tokens"]
                or counts["reasoning_tokens"] > counts["output_tokens"]
                or counts["total_tokens"] != counts["input_tokens"] + counts["output_tokens"]):
            raise ValueError("Invalid cumulative session counters")
    if delta(interval["final"], interval["baseline"]) != usage or usage["total_tokens"] <= 0:
        raise ValueError("Session interval does not match positive measured usage")
    return interval


def validate_attribution(amendments):
    """Legacy reconciliation excludes its entire thread; intervals may not overlap."""
    groups = {}
    for a in amendments:
        groups.setdefault(a["thread_sha256"], []).append(a)
    for group in groups.values():
        if len(group) == 1:
            continue
        if any("interval" not in a for a in group):
            raise ValueError("Thread already attributed by whole-thread reconciliation")
        intervals = sorted((a["interval"] for a in group),
                           key=lambda i: i["baseline"]["total_tokens"])
        turns = set()
        previous = None
        for i in intervals:
            if turns.intersection(i["turn_sha256s"]):
                raise ValueError("Native turn already attributed")
            turns.update(i["turn_sha256s"])
            if previous is not None:
                # Also reject inconsistent component counters across an uncharged gap.
                delta(i["baseline"], previous["final"])
            previous = i


def evidence(path):
    data, source = read_export(path)
    if (not isinstance(data, dict) or set(data) != {"schema_version", "mode",
            "closed_turns_confirmed", "scope_disjoint_confirmed", "turn_ids", "telemetry"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or data["mode"] not in MODES or data["closed_turns_confirmed"] is not True
            or data["scope_disjoint_confirmed"] is not True
            or not isinstance(data["turn_ids"], list) or not 1 <= len(data["turn_ids"]) <= 2000
            or any(not isinstance(t, str) or not IDENT.fullmatch(t) for t in data["turn_ids"])
            or len(set(data["turn_ids"])) != len(data["turn_ids"])
            or not isinstance(data["telemetry"], dict)
            or data["telemetry"].get("session_stopped") is not False):
        raise ValueError("Require an explicitly closed, disjoint turn interval in a reused session")
    observed = analyze(data["telemetry"], source)
    # The normal adapter requires a stopped session for whole-thread reconciliation.
    # Here the session is intentionally not stopped: only the selected turns ended.
    if observed["coverage"]["reasons"] != ["session-stop-unconfirmed"]:
        raise ValueError("Incomplete turn usage evidence")
    actual = []
    for e in data["telemetry"]["events"]:
        turn = e["params"]["turnId"]
        if not actual or turn != actual[-1]:
            actual.append(turn)
    if actual != data["turn_ids"]:
        raise ValueError("Observed ordered turns differ from declared interval")
    thread = digest({"host": observed["host"], "thread_id": observed["thread_id"]})
    interval = {"mode": data["mode"], "baseline": observed["baseline"], "final": observed["final"],
                "turn_sha256s": [digest([thread, t]) for t in actual],
                "disjoint_scope_confirmed": True}
    usage = observed["observed_usage"]
    validate_interval(interval, usage)
    proof = {"source_sha256": source, "thread_sha256": thread,
             "evidence_sha256": digest({"report": observed, "interval": interval}),
             "usage": usage, "interval": interval}
    return observed["dispatch_id"], proof


def proposal(vault, project, policy, rows, dispatch, proof):
    if policy is None:
        raise ValueError("Configure local budget first")
    matches = [r for r in rows if r["dispatch_id"] == dispatch]
    if len(matches) != 1:
        raise ValueError("Unknown dispatch")
    row = matches[0]
    if "reconciliation" in row:
        a = row["reconciliation"]
        if any(a.get(k) != v for k, v in proof.items()):
            raise ValueError("Dispatch already reconciled with different attribution")
        return {"status": "already-reconciled", "dispatch_id": dispatch,
                "accounted_tokens": charge(row), "preview_sha256": a["preview_sha256"],
                "ledger_changed": False, "authorization": "none"}, row
    if row["phase"] != "owner" or row["status"] == "reserved" or row["total_tokens"] is not None:
        raise ValueError("Only settled owner attempts with unknown usage are eligible")
    if any(r["status"] == "reserved" for r in rows):
        raise ValueError("Outstanding reservations must be resolved first")
    before = totals(rows)["accounted_tokens"]
    after = before - charge(row) + proof["usage"]["total_tokens"]
    body = {"project": project, "dispatch_id": dispatch, "original_row_sha256": digest(row),
            "ledger_sha256": digest(rows), "policy_sha256": digest(policy), **proof,
            "previous_accounted_tokens": charge(row), "new_accounted_tokens": proof["usage"]["total_tokens"],
            "project_accounted_before": before, "project_accounted_after": after,
            "project_allowance": policy["project_tokens"],
            "project_remaining_after": policy["project_tokens"] - after,
            "over_reservation": proof["usage"]["total_tokens"] > row["reserved_tokens"]}
    confirmation = digest({"vault": str(Path(vault).resolve(strict=True)), "session_proposal": body})
    # Verify the prospective ledger (including all other attributed intervals)
    # before showing a preview. No write and no mutation of the original rows.
    trial = replacement(row, proof, body["original_row_sha256"], confirmation, "preview-only", "preview-only")
    validate_ledger({"schema_version": 3, "attempts": [trial if r is row else r for r in rows]})
    return {"status": "preview", **body, "preview_sha256": confirmation,
            "ledger_changed": False, "authorization": "none",
            "limitations": "Only attested closed turns, not a stopped session. Legacy known usage, other projects and "
                           "parent/child overlap cannot be independently checked. Verify disjoint scope before approval. "
                           "No task acceptance, reservation or native stop."}, row


def replacement(row, proof, original, preview, approval, at):
    return dict(row, total_tokens=proof["usage"]["total_tokens"],
                reconciliation={**proof, "original_row_sha256": original,
                                "preview_sha256": preview, "approval_ref": approval,
                                "reconciled_at": at})


def reconcile_interval(vault, project, path, *, apply=False, actor=None,
                       confirm_sha256=None, approval_ref=None):
    if apply:
        if (actor != "executive-producer" or not isinstance(confirm_sha256, str)
                or not HEX.fullmatch(confirm_sha256) or not isinstance(approval_ref, str)
                or not APPROVAL_REF.fullmatch(approval_ref)):
            raise ValueError("Explicit producer approval, exact preview digest and private reference required")
    elif any(x is not None for x in (actor, confirm_sha256, approval_ref)):
        raise ValueError("Approval arguments require apply")
    dispatch, proof = evidence(path)
    if not apply:
        policy, rows = state(vault, project)
        return proposal(vault, project, policy, rows, dispatch, proof)[0]
    with locked(vault, project) as ledger:
        policy, rows = state(vault, project)
        result, row = proposal(vault, project, policy, rows, dispatch, proof)
        if result["preview_sha256"] != confirm_sha256:
            raise ValueError("Session interval preview changed; review again")
        if result["status"] == "already-reconciled":
            if row["reconciliation"]["approval_ref"] != approval_ref:
                raise ValueError("Replay approval reference differs")
            return result
        amended = replacement(row, proof, result["original_row_sha256"],
                              confirm_sha256, approval_ref, now())
        save(ledger, [amended if r is row else r for r in rows])
        return {**result, "status": "reconciled", "ledger_changed": True,
                "reconciliation": amended["reconciliation"]}
