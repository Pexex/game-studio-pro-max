"""Explicit, atomic reconciliation of previously unknown settled usage.

The producer supplies a selected private telemetry export and approves an exact
preview. No host authentication, policy change, inference or ledger reset.
"""
from pathlib import Path

from tools.studio_budget import (APPROVAL_REF, HEX, charge, locked, save, state, totals)
from tools.studio_checkpoint import digest
from tools.studio_tasks import now
from tools.studio_telemetry import analyze, read_export


def evidence(path):
    data, source_sha = read_export(path)
    result = analyze(data, source_sha)
    if result["status"] != "candidate-for-review" or result["usage_candidate"] is None:
        raise ValueError("Incomplete usage evidence; do not reconcile")
    return result


def proposal(vault, project, policy, rows, observed):
    if policy is None:
        raise ValueError("Configure local budget policy first")
    matches = [r for r in rows if r["dispatch_id"] == observed["dispatch_id"]]
    if len(matches) != 1:
        raise ValueError("Unknown dispatch")
    row = matches[0]
    usage = observed["usage_candidate"]
    proof = {"source_sha256": observed["source_sha256"],
             "thread_sha256": digest({"host": observed["host"], "thread_id": observed["thread_id"]}),
             "evidence_sha256": digest(observed), "usage": usage}
    if "reconciliation" in row:
        existing = row["reconciliation"]
        if "interval" in existing or any(existing[k] != v for k, v in proof.items()):
            raise ValueError("Dispatch already reconciled with different evidence")
        return {"status": "already-reconciled", "dispatch_id": row["dispatch_id"],
                "accounted_tokens": charge(row), "preview_sha256": existing["preview_sha256"],
                "ledger_changed": False, "authorization": "none"}, row, proof
    if row["status"] == "reserved" or row["total_tokens"] is not None:
        raise ValueError("Only settled attempts with unknown usage are eligible")
    if any(r["status"] == "reserved" for r in rows):
        raise ValueError("Finish or reconcile all outstanding reservations before historical correction")
    for other in rows:
        previous = other.get("reconciliation")
        if previous and any(previous[k] == proof[k] for k in
                            ("source_sha256", "thread_sha256", "evidence_sha256")):
            raise ValueError("Source or thread already attributed; one reconciled interval per thread per project")
    before = totals(rows)["accounted_tokens"]
    after = before - charge(row) + usage["total_tokens"]
    body = {"project": project, "dispatch_id": row["dispatch_id"],
            "original_row_sha256": digest(row), "ledger_sha256": digest(rows),
            "policy_sha256": digest(policy), **proof,
            "previous_accounted_tokens": charge(row), "new_accounted_tokens": usage["total_tokens"],
            "project_accounted_before": before, "project_accounted_after": after,
            "project_allowance": policy["project_tokens"],
            "project_remaining_after": policy["project_tokens"] - after,
            "over_reservation": usage["total_tokens"] > row["reserved_tokens"]}
    confirmation = digest({"vault": str(Path(vault).resolve(strict=True)), "proposal": body})
    return {"status": "preview", **body, "preview_sha256": confirmation,
            "ledger_changed": False, "authorization": "none",
            "limitations": "Operator-selected telemetry and approval reference are not authenticated. Confirm unique attribution, completeness and host scope; no policy or task change."}, row, proof


def reconcile(vault, project, path, *, apply=False, actor=None, confirm_sha256=None, approval_ref=None):
    if apply:
        if (actor != "executive-producer" or not isinstance(confirm_sha256, str)
                or not HEX.fullmatch(confirm_sha256) or not isinstance(approval_ref, str)
                or not APPROVAL_REF.fullmatch(approval_ref)):
            raise ValueError("Explicit producer approval, exact preview digest and private approval reference required")
    elif any(x is not None for x in (actor, confirm_sha256, approval_ref)):
        raise ValueError("Approval arguments require --apply")
    observed = evidence(path)
    if not apply:
        policy, rows = state(vault, project)
        result, _, _ = proposal(vault, project, policy, rows, observed)
        return result
    with locked(vault, project) as ledger:
        policy, rows = state(vault, project)
        result, row, proof = proposal(vault, project, policy, rows, observed)
        if result["preview_sha256"] != confirm_sha256:
            raise ValueError("Reconciliation preview changed; review again")
        if result["status"] == "already-reconciled":
            if row["reconciliation"]["approval_ref"] != approval_ref:
                raise ValueError("Replay approval reference differs")
            return result
        amendment = {**proof, "original_row_sha256": result["original_row_sha256"],
                     "preview_sha256": confirm_sha256, "approval_ref": approval_ref,
                     "reconciled_at": now()}
        row["total_tokens"] = proof["usage"]["total_tokens"]
        row["reconciliation"] = amendment
        # Preserve reservation, outcome and original settlement timestamp.
        # One atomic ledger write includes both charge and audit metadata.
        save(ledger, rows)
        return {**result, "status": "reconciled", "ledger_changed": True,
                "reconciliation": amendment}
