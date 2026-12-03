"""Local, explicit governance for the budget policy; no authenticated authority.

A governed policy and its approval history share one atomic file. Legacy plain
policies remain readable until explicitly adopted; no historical ratification.
"""
import json
import os
from pathlib import Path
import tempfile

from tools.studio_budget import (APPROVAL_REF, HEX, MAX_BYTES, load, locked, paths,
                                 state, totals, validate_policy)
from tools.studio_checkpoint import digest
from tools.studio_tasks import now
from tools.studio_telemetry import object_without_duplicates

MAX_HISTORY = 100
RECORD_KEYS = {"kind", "before", "after", "reason", "approval_ref", "approved_at",
               "preview_sha256", "previous_record_sha256", "record_sha256"}


def reason_valid(value):
    return isinstance(value, str) and 1 <= len(value.strip()) <= 1000 and len(value) <= 1000


def hex_valid(value):
    return isinstance(value, str) and HEX.fullmatch(value) is not None


def validate_document(document):
    if not isinstance(document, dict):
        raise ValueError("Invalid budget policy document")
    if document.get("schema_version") == 1:
        return validate_policy(document), []
    if (type(document.get("schema_version")) is not int or document["schema_version"] != 2
            or set(document) != {"schema_version", "active", "history"}
            or not isinstance(document["history"], list)
            or not 1 <= len(document["history"]) <= MAX_HISTORY):
        raise ValueError("Invalid governed budget policy")
    active = validate_policy(document["active"])
    previous = None
    for i, row in enumerate(document["history"]):
        if (not isinstance(row, dict) or set(row) != RECORD_KEYS
                or row["kind"] != ("adopt" if i == 0 else "change")
                or not reason_valid(row["reason"])
                or not isinstance(row["approval_ref"], str)
                or not APPROVAL_REF.fullmatch(row["approval_ref"])
                or not isinstance(row["approved_at"], str) or not 1 <= len(row["approved_at"]) <= 100
                or not hex_valid(row["preview_sha256"]) or not hex_valid(row["record_sha256"])
                or row["previous_record_sha256"] != (previous["record_sha256"] if previous else None)):
            raise ValueError("Invalid budget policy approval history")
        before, after = validate_policy(row["before"]), validate_policy(row["after"])
        if ((previous is None and before != after)
                or (previous is not None and (previous["after"] != before or before == after))
                or digest({k: v for k, v in row.items() if k != "record_sha256"}) != row["record_sha256"]):
            raise ValueError("Budget policy approval chain mismatch")
        previous = row
    if active != previous["after"]:
        raise ValueError("Active budget policy differs from approved history")
    return active, document["history"]


def active_policy(document):
    return validate_document(document)[0]


def governance_summary(document):
    _, history = validate_document(document)
    return {"status": "governed" if history else "legacy-unverified",
            "approved_records": len(history),
            "last_record_sha256": history[-1]["record_sha256"] if history else None,
            "limitations": "Local consistency checks only; no authenticated approval or tamper-proof storage."}


def read_proposal(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("Select a regular private policy proposal")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Policy proposal exceeds byte limit")
    return validate_policy(json.loads(raw.decode("utf-8"), object_pairs_hook=object_without_duplicates))


def inspect_policy(vault, project):
    _, path, _, _ = paths(vault, project)
    policy, rows = state(vault, project)
    if policy is None:
        return {"status": "unconfigured", "authorization": "none"}
    document = load(path)
    active, history = validate_document(document)
    if active != policy:
        raise ValueError("Policy changed during inspection")
    return {"status": "governed" if history else "legacy-unverified", "policy": active,
            "history": history, "ledger_totals": totals(rows), "authorization": "none",
            "limitations": "Adoption records the current baseline, not approval of prior edits."}


def preview(vault, project, document, rows, proposed, reason):
    active, history = validate_document(document)
    if not reason_valid(reason):
        raise ValueError("Provide a nonempty bounded justification")
    validate_policy(proposed)
    if any(r["status"] == "reserved" for r in rows):
        raise ValueError("Reconcile outstanding reservations before changing policy")
    if len(history) >= MAX_HISTORY:
        raise ValueError("Policy history capacity reached; do not truncate history")
    if not history and proposed != active:
        raise ValueError("First explicitly adopt the current policy without changing values")
    if history and proposed == active:
        raise ValueError("No policy values changed")
    used = totals(rows)["accounted_tokens"]
    changes = {k: {"before": active[k], "after": proposed[k]} for k in active
               if active[k] != proposed[k]}
    body = {"project": project, "kind": "change" if history else "adopt",
            "before": active, "after": proposed, "changes": changes, "reason": reason,
            "policy_document_sha256": digest(document), "ledger_sha256": digest(rows),
            "previous_record_sha256": history[-1]["record_sha256"] if history else None,
            "accounted_tokens": used, "remaining_before": active["project_tokens"] - used,
            "remaining_after": proposed["project_tokens"] - used,
            "review_protection_reduced": any(proposed[k] < active[k] for k in
                                             ("project_review_reserve", "task_review_reserve"))}
    return {"status": "preview", **body,
            "preview_sha256": digest({"vault": str(Path(vault).resolve(strict=True)), "proposal": body}),
            "policy_changed": False, "authorization": "none",
            "limitations": "Approval must be explicit and external to the CLI; adoption does not ratify earlier changes."}


def write_document(path, document):
    validate_document(document)
    raw = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(raw) > MAX_BYTES:
        raise ValueError("Policy history exceeds byte limit")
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


def change_policy(vault, project, source, *, reason, apply=False, actor=None,
                  confirm_sha256=None, approval_ref=None):
    if apply:
        if (actor != "executive-producer" or not hex_valid(confirm_sha256)
                or not isinstance(approval_ref, str) or not APPROVAL_REF.fullmatch(approval_ref)):
            raise ValueError("Specific producer approval, exact digest and private approval reference required")
    elif any(x is not None for x in (actor, confirm_sha256, approval_ref)):
        raise ValueError("Approval arguments require --apply")
    proposed = read_proposal(source)
    _, path, _, _ = paths(vault, project)

    def read_current():
        active, rows = state(vault, project)
        if active is None:
            raise ValueError("Configure an initial budget before governance adoption")
        document = load(path)
        if active_policy(document) != active:
            raise ValueError("Policy changed during inspection")
        return document, rows

    if not apply:
        document, rows = read_current()
        return preview(vault, project, document, rows, proposed, reason)

    with locked(vault, project):
        document, rows = read_current()
        result = preview(vault, project, document, rows, proposed, reason)
        if result["preview_sha256"] != confirm_sha256:
            raise ValueError("Policy preview changed; review and approve again")
        _, history = validate_document(document)
        if any(row["approval_ref"] == approval_ref for row in history):
            raise ValueError("Use a new approval reference for each policy decision")
        record = {k: result[k] for k in ("kind", "before", "after", "reason",
                                        "preview_sha256", "previous_record_sha256")}
        record.update(approval_ref=approval_ref, approved_at=now())
        record["record_sha256"] = digest(record)
        write_document(path, {"schema_version": 2, "active": proposed, "history": history + [record]})
        return {**result, "status": "applied", "policy_changed": result["kind"] == "change",
                "governance_changed": True, "record": record}
