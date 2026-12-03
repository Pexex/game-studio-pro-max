"""Supervised local director workflow. No native invocation or task auto-approval."""
import argparse
import json
from pathlib import Path

from tools.studio_budget import (state, reservation_row, reserve_many, settle, totals,
                                 identifier, OUTCOMES)
from tools.studio_checkpoint import digest
from tools.studio_dispatch import prepare, inspect_result
from tools.studio_intelligence import HOSTS, COMPLEXITY, RISK, ROOT
from tools.studio_native_catalog import read_json, MAX_BYTES
from tools.studio_parallel import preview as parallel_preview, active_slots, MAX_ACTIVE, MAX_TASKS
from tools.studio_tasks import task_path, read, scheduling

TASK_KEYS = {"task_id", "complexity", "risk", "required_notes"}
OPTIONAL_KEYS = {"optional_notes", "operation", "cross_domain", "uncertain", "auto_context", "context_limits"}


def validate_request(request):
    if (not isinstance(request, dict) or set(request) != {"host", "tasks"}
            or request["host"] not in HOSTS or not isinstance(request["tasks"], list)
            or not 1 <= len(request["tasks"]) <= MAX_ACTIVE):
        raise ValueError("Expected one native host and 1..4 task specifications")
    seen = set()
    for spec in request["tasks"]:
        if (not isinstance(spec, dict) or not TASK_KEYS <= set(spec)
                or not set(spec) <= TASK_KEYS | OPTIONAL_KEYS
                or not identifier(spec["task_id"], "TASK-", 32)
                or spec["task_id"] in seen
                or spec["complexity"] not in COMPLEXITY or spec["risk"] not in RISK
                or spec.get("operation", "implement") not in ("design", "implement", "summarize")
                or any(type(spec.get(k, False)) is not bool for k in
                       ("cross_domain", "uncertain", "auto_context"))):
            raise ValueError("Invalid or duplicate runtime task specification")
        if "context_limits" in spec:
            from tools.studio_context_governor import validate_limits
            validate_limits(spec["context_limits"])
        for key, minimum in (("required_notes", 1), ("optional_notes", 0)):
            notes = spec.get(key, [])
            if (not isinstance(notes, list) or not minimum <= len(notes) <= 10
                    or any(not isinstance(n, str) or not 1 <= len(n) <= 512 for n in notes)):
                raise ValueError("Invalid project note selection")
        seen.add(spec["task_id"])
    return request


def status(vault, project, limit=4):
    if type(limit) is not int or not 1 <= limit <= MAX_ACTIVE:
        raise ValueError("Parallel limit must be 1..4")
    policy, rows = state(vault, project)
    active = [r for r in rows if r["status"] == "reserved"]
    try:
        active_slots(vault, project, rows)
    except (ValueError, OSError, KeyError, TypeError):
        # Preserve visibility of outstanding reservations even when scheduling is unsafe.
        wave = {"status": "blocked", "reason": "outstanding-reservation-reconciliation",
                "candidates": [], "authorization": "none"}
    else:
        wave = parallel_preview(vault, project, limit)
    directory = task_path(vault, project, "TASK-" + "0"*32).parent
    actions = []
    paths = []
    for path in directory.glob("TASK-*.md"):
        paths.append(path)
        if len(paths) > MAX_TASKS:
            raise ValueError("Task scan limit exceeded")
    for path in sorted(paths):
        task = read(task_path(vault, project, path.stem))
        task_rows = [r for r in rows if r["task_id"] == task["id"]]
        if any(r["status"] == "reserved" for r in task_rows):
            action = "reconcile-native-session"
        elif task["status"] == "proposed":
            action = "producer-approve-or-cancel"
        elif task["status"] == "approved":
            action = "explicit-owner-start-when-dependencies-done"
        elif task["status"] == "in_progress":
            owner = [r for r in task_rows if r["phase"] == "owner"]
            action = ("inspect-completed-owner-result-before-submit-or-retry"
                      if owner and owner[-1]["status"] == "completed" else "prepare-owner-wave")
        elif task["status"] == "submitted":
            review = [r for r in task_rows if r["phase"] == "review"]
            if not task["plan"]["reviewer"]:
                action = "producer-inspect-before-close"
            elif review and review[-1]["status"] == "completed":
                action = "reviewer-inspect-before-accept-or-reject"
            else:
                action = "prepare-independent-review"
        elif task["status"] == "reviewed":
            action = "producer-inspect-before-close"
        else:
            continue
        actions.append({"task_id": task["id"], "status": task["status"], "action": action,
                        "priority": scheduling(task["plan"])[0]})
    actions.sort(key=lambda r: (-r["priority"], r["task_id"]))
    return {"status": "advisory", "budget_configured": policy is not None,
            "totals": totals(rows), "active_attempt_count": len(active), "active_attempts": active[:MAX_ACTIVE],
            "scheduler": wave, "action_count": len(actions), "actions": actions[:20],
            "authorization": "none",
            "limitations": "Suggested next steps, not verified acceptance or current native session status. No task transition."}


def plan_wave(vault, project, request, *, catalog, policy, root=ROOT):
    """Build all packets and simulate the real admission checks without writing."""
    validate_request(request)
    budget_policy, rows = state(vault, project)
    if budget_policy is None:
        raise ValueError("Configure Token Governor before runtime planning")
    if catalog is None or policy is None:
        raise ValueError("Operator native catalog and policy required")
    selected = []
    for spec in request["tasks"]:
        task = read(task_path(vault, project, spec["task_id"]))
        if task["status"] not in ("in_progress", "submitted"):
            raise ValueError("Explicit task approval and start required")
        phase = "review" if task["status"] == "submitted" else "owner"
        if phase == "review" and not task["plan"]["reviewer"]:
            raise ValueError("No independent reviewer assigned")
        selected.append((task, phase, spec))
    selected.sort(key=lambda x: (x[1] != "review", -scheduling(x[0]["plan"])[0], x[0]["id"]))
    packets, simulated = [], list(rows)
    for task, phase, spec in selected:
        params = dict(spec)
        params.pop("task_id")
        packet = prepare(vault, project, task["id"], request["host"], phase=phase,
                         catalog=catalog, policy=policy, root=root, **params)
        if packet["status"] != "awaiting-native-confirmation":
            raise ValueError("Dispatch blocked: " + packet["reason"])
        if packet["contract"]["task_sha256"] != digest(task):
            raise ValueError("Task changed during planning")
        # The exact same gate is used by reserve_many under the budget lock.
        row = reservation_row(vault, project, packet, budget_policy, simulated)
        simulated.append(row)
        packets.append(packet)
    body = {"schema_version": 1, "project": project, "request": request,
            "packets": packets, "budget_policy_sha256": digest(budget_policy),
            "ledger_sha256": digest(rows), "reservation_tokens":
            sum(p["contract"]["budget"]["reservation_tokens"] for p in packets)}
    result = {"status": "awaiting-producer-confirmation", "wave_sha256": digest(body),
              "wave": body, "authorization": "none"}
    if len(json.dumps(result, ensure_ascii=False, indent=2).encode("utf-8")) > MAX_BYTES:
        raise ValueError("Wave exceeds portable JSON size limit")
    return result


def wave_summary(bundle):
    body = bundle["wave"]
    return {"status": bundle["status"], "wave_sha256": bundle["wave_sha256"],
            "reservation_tokens": body["reservation_tokens"],
            "packets": [{"dispatch_id": p["dispatch_id"],
                         **{k: p["contract"][k] for k in ("task_id", "phase", "role", "host",
                                                         "profile", "model", "effort", "context_chars")},
                         **({"context_governor": p["context_governor"]} if "context_governor" in p else {}),
                         "write_path_count": len(p["contract"]["write_paths"]),
                         "write_path_preview": p["contract"]["write_paths"][:3],
                         "parallel_scope_declared": p["contract"]["parallel_scope"] is not None}
                        for p in body["packets"]],
            "authorization": "none",
            "limitations": "Summary only. Use CLI plan to retain complete packets before reserving."}


def check_bundle(bundle, project):
    if (not isinstance(bundle, dict) or set(bundle) != {"status", "wave_sha256", "wave", "authorization"}
            or bundle["status"] != "awaiting-producer-confirmation" or bundle["authorization"] != "none"
            or bundle["wave_sha256"] != digest(bundle["wave"])
            or bundle["wave"]["project"] != project or bundle["wave"]["schema_version"] != 1):
        raise ValueError("Invalid or inconsistent wave bundle")
    return bundle["wave"]


def reserve_wave(vault, project, bundle, *, actor, confirm_sha256, catalog, policy, root=ROOT):
    body = check_bundle(bundle, project)
    if actor != "executive-producer" or confirm_sha256 != bundle["wave_sha256"]:
        raise ValueError("Explicit producer confirmation of exact wave required")
    # Re-read task revisions, notes, framework, model metadata and budget.
    fresh = plan_wave(vault, project, body["request"], catalog=catalog, policy=policy, root=root)
    if fresh != bundle:
        raise ValueError("Wave changed; inspect a fresh plan before reserving")
    result = reserve_many(vault, project, fresh["wave"]["packets"],
                          expected_ledger_sha256=body["ledger_sha256"],
                          expected_policy_sha256=body["budget_policy_sha256"])
    return {"status": "reserved-awaiting-native-launch", "wave_sha256": bundle["wave_sha256"],
            "attempts": result["attempts"], "authorization": "none",
            "next_step": "Retain original wave; operator confirms included usage and host permissions before manual native launch.",
            "limitations": "Accounting only. No launch or task transition. Recheck actual native settings and source state at launch."}


def result_preview(vault, project, bundle, result):
    body = check_bundle(bundle, project)
    if not isinstance(result, dict):
        raise ValueError("Expected structured native result")
    matches = [p for p in body["packets"] if p["dispatch_id"] == result.get("dispatch_id")]
    if len(matches) != 1:
        raise ValueError("Result does not identify one packet in wave")
    packet = matches[0]
    contract = packet["contract"]
    _, rows = state(vault, project)
    active = [r for r in rows if r["dispatch_id"] == packet["dispatch_id"] and r["status"] == "reserved"]
    if len(active) != 1:
        raise ValueError("Expected one outstanding reservation")
    row = active[0]
    if (any(row[k] != contract[k] for k in ("task_id", "phase", "role", "model", "effort"))
            or row["reserved_tokens"] != contract["budget"]["reservation_tokens"]):
        raise ValueError("Reservation does not match packet")
    checked = inspect_result(vault, project, contract["task_id"], packet, result)
    token_count = checked["usage"]["total_tokens"]
    allowed = ["failed", "abandoned"]
    if checked["status"] == "candidate-for-human-review":
        allowed.insert(0, "completed")
    binding = {"wave_sha256": bundle["wave_sha256"], "reservation_sha256": digest(row),
               "result_sha256": digest(result), "allowed_outcomes": allowed}
    return {"status": checked["status"], "settlement_sha256": digest(binding),
            "dispatch_id": row["dispatch_id"], "task_id": row["task_id"],
            "phase": row["phase"], "issues": checked["issues"], "allowed_outcomes": allowed,
            "reported_total_tokens": token_count,
            "accounted_tokens_if_settled": row["reserved_tokens"] if token_count is None else token_count,
            "over_reservation": token_count is not None and token_count > row["reserved_tokens"],
            "authorization": "none", "task_transition": None,
            "limitations": "Reported evidence/settings/usage are not independently verified. Stop native session before settlement."}


def settle_result(vault, project, bundle, result, *, actor, confirm_sha256, outcome, session_stopped):
    if actor != "executive-producer" or session_stopped is not True or outcome not in OUTCOMES:
        raise ValueError("Producer must confirm native session stopped and select outcome")
    checked = result_preview(vault, project, bundle, result)
    if confirm_sha256 != checked["settlement_sha256"] or outcome not in checked["allowed_outcomes"]:
        raise ValueError("Settlement changed or outcome not supported by result")
    receipt = settle(vault, project, checked["dispatch_id"], outcome, checked["reported_total_tokens"])
    return {"status": "settled-awaiting-task-decision", "attempt": receipt["attempt"],
            "accounted_tokens": receipt["accounted_tokens"], "over_reservation": receipt["over_reservation"],
            "authorization": "none", "task_transition": None,
            "next_step": ("Inspect actual evidence before explicit submit/accept/reject/close."
                          if outcome == "completed" else "Inspect blockers and retry budget or escalate."),
            "limitations": "No automatic task acceptance, retry, or native session control."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault", required=True)
    p.add_argument("--project", required=True)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    for name in ("plan", "reserve"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--catalog", type=Path, required=True)
        cmd.add_argument("--policy", type=Path, required=True)
        cmd.add_argument("--request" if name == "plan" else "--wave", type=Path, required=True)
        if name == "reserve":
            cmd.add_argument("--actor", required=True)
            cmd.add_argument("--confirm-sha256", required=True)
    for name in ("inspect-result", "settle-result"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--wave", type=Path, required=True)
        cmd.add_argument("--result", type=Path, required=True)
        if name == "settle-result":
            cmd.add_argument("--actor", required=True)
            cmd.add_argument("--confirm-sha256", required=True)
            cmd.add_argument("--outcome", choices=OUTCOMES, required=True)
            cmd.add_argument("--session-stopped", action="store_true")
    a = p.parse_args()
    try:
        if a.command == "status":
            output = status(a.vault, a.project)
        elif a.command == "plan":
            output = plan_wave(a.vault, a.project, read_json(a.request),
                               catalog=read_json(a.catalog), policy=read_json(a.policy))
        elif a.command == "reserve":
            output = reserve_wave(a.vault, a.project, read_json(a.wave), actor=a.actor,
                                  confirm_sha256=a.confirm_sha256, catalog=read_json(a.catalog),
                                  policy=read_json(a.policy))
        elif a.command == "inspect-result":
            output = result_preview(a.vault, a.project, read_json(a.wave), read_json(a.result))
        else:
            output = settle_result(a.vault, a.project, read_json(a.wave), read_json(a.result),
                                   actor=a.actor, confirm_sha256=a.confirm_sha256,
                                   outcome=a.outcome, session_stopped=a.session_stopped)
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        p.exit(2, "Runtime operation refused: %s\n" % exc)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
