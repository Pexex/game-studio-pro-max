"""Read-only hybrid execution strategy recommendation for an existing task.

Estimates and capability assertions are not native telemetry or permissions.
No inference, reservations, transitions, configuration changes or launches.
"""
import argparse
import json

from tools.studio_budget import state, evaluate, totals
from tools.studio_checkpoint import digest
from tools.studio_intelligence import recommend, HOSTS, COMPLEXITY, RISK
from tools.studio_tasks import task_path, read, blockers
from tools.studio_t0 import OPERATIONS as T0_OPERATIONS
from tools.studio_telemetry import read_export

MODES = ("direct", "virtual-specialist", "delegated", "studio")
OPERATIONS = ("deterministic", "design", "implement", "summarize")
MAX_TOKENS = 10**9
FLAGS = ("cross_domain", "uncertain", "material", "specialty_needed",
         "t0_covers_task", "reviewer_available")


def validate_request(request):
    if (not isinstance(request, dict)
            or set(request) != {"schema_version", "host", "operation", "complexity", "risk",
                                "t0_operation", "options", *FLAGS}
            or type(request["schema_version"]) is not int or request["schema_version"] != 1
            or request["host"] not in HOSTS or request["operation"] not in OPERATIONS
            or request["complexity"] not in COMPLEXITY or request["risk"] not in RISK
            or any(type(request[k]) is not bool for k in FLAGS)
            or not isinstance(request["options"], dict) or not set(request["options"]) <= set(MODES)):
        raise ValueError("Invalid delegation request")
    if request["operation"] == "deterministic":
        if request["t0_operation"] is not None and request["t0_operation"] not in T0_OPERATIONS:
            raise ValueError("Unknown T0 operation")
    elif request["t0_operation"] is not None or request["t0_covers_task"]:
        raise ValueError("Cognitive work cannot claim deterministic coverage")
    if request["t0_covers_task"] and request["t0_operation"] is None:
        raise ValueError("Explicit T0 operation required")
    for mode, option in request["options"].items():
        if (not isinstance(option, dict)
                or set(option) != {"owner_tokens", "coordination_tokens", "review_tokens",
                                   "capability_confirmed", "scope_confirmed", "basis_sha256"}
                or any(type(option[k]) is not bool for k in ("capability_confirmed", "scope_confirmed"))
                or not isinstance(option["basis_sha256"], str)
                or len(option["basis_sha256"]) != 64
                or any(c not in "0123456789abcdef" for c in option["basis_sha256"])):
            raise ValueError("Invalid strategy estimate")
        for key in ("owner_tokens", "coordination_tokens", "review_tokens"):
            v = option[key]
            if v is not None and (type(v) is not int or not 0 <= v <= MAX_TOKENS):
                raise ValueError("Invalid estimated token count")
    return request


def advise(vault, project, task_id, request):
    validate_request(request)
    task = read(task_path(vault, project, task_id))
    plan = task["plan"]
    policy, rows = state(vault, project)
    task_rows = [r for r in rows if r["task_id"] == task_id]
    failures = sum(r["phase"] == "owner" and r["status"] in ("failed", "abandoned")
                   for r in task_rows)
    reviewer = plan["reviewer"]
    review_required = bool(reviewer or request["material"] or request["risk"] in ("high", "critical"))
    intelligence = recommend(plan["owner"], request["host"], request["operation"],
                             request["complexity"], request["risk"], failures=min(failures, 3),
                             cross_domain=request["cross_domain"], uncertain=request["uncertain"],
                             material=request["material"])
    gates = []
    if task["status"] not in ("proposed", "approved", "in_progress"):
        gates.append("owner-phase-unavailable")
    if blockers(vault, project, task):
        gates.append("task-dependencies-blocked")
    if any(r["status"] == "reserved" for r in task_rows):
        gates.append("unsettled-task-attempt")
    if failures >= 2:
        gates.append("stop-and-review-prior-failures")
    if review_required and (not reviewer or reviewer == plan["owner"]):
        gates.append("independent-reviewer-not-declared")
    if review_required and not request["reviewer_available"]:
        gates.append("independent-review-unconfirmed")
    owner_budget = evaluate(policy, rows, task_id, "owner", plan["owner"], bool(reviewer))
    review_budget = evaluate(policy, rows, task_id, "review", reviewer, True) if reviewer else None
    review_reasons = []
    if review_required:
        if review_budget is None or review_budget["status"] != "candidate":
            review_reasons.append("review-budget-unavailable")
    candidates = []
    selected = None
    status = "blocked"
    if request["operation"] == "deterministic":
        if not request["t0_covers_task"]:
            gates.append("deterministic-coverage-unconfirmed")
        if not gates and not review_reasons:
            selected = "t0"
            status = "candidate-for-approval"
    else:
        if owner_budget["status"] != "candidate":
            gates.append("owner-budget-unavailable")
        gates.extend(review_reasons)
        for mode in MODES:
            opt = request["options"].get(mode)
            if opt is None:
                continue
            reasons = []
            if not opt["capability_confirmed"]:
                reasons.append("capability-unconfirmed")
            if not opt["scope_confirmed"]:
                reasons.append("scope-unconfirmed")
            if mode == "direct" and request["specialty_needed"]:
                reasons.append("specialty-needed")
            if mode == "virtual-specialist" and not request["specialty_needed"]:
                reasons.append("no-specialty-required")
            if mode == "studio" and not request["cross_domain"]:
                reasons.append("multi-domain-benefit-unconfirmed")
            estimates = [opt[k] for k in ("owner_tokens", "coordination_tokens", "review_tokens")]
            total = None if None in estimates else sum(estimates)
            if total is None:
                reasons.append("estimate-incomplete")
            else:
                own = opt["owner_tokens"] + opt["coordination_tokens"]
                if opt["owner_tokens"] == 0:
                    reasons.append("cognitive-owner-estimate-zero")
                if review_required and opt["review_tokens"] == 0:
                    reasons.append("review-estimate-missing")
                if not review_required and opt["review_tokens"] != 0:
                    reasons.append("undeclared-review-scope")
                if policy is not None:
                    if own > policy["owner_attempt_tokens"]:
                        reasons.append("owner-estimate-exceeds-allowance")
                    if opt["review_tokens"] > policy["review_attempt_tokens"]:
                        reasons.append("review-estimate-exceeds-allowance")
                    # Check combined fixed reservations as well as the estimates:
                    # an owner reservation must not consume the review's capacity.
                    required = policy["owner_attempt_tokens"] + (
                        policy["review_attempt_tokens"] if review_required else 0)
                    if (required > policy["project_tokens"] - totals(rows)["accounted_tokens"]
                            or required > policy["task_tokens"] - totals(task_rows)["accounted_tokens"]):
                        reasons.append("combined-reservations-exceed-remaining-budget")
            candidates.append({"mode": mode, "estimated_total_tokens": total,
                               "owner_tokens": opt["owner_tokens"],
                               "coordination_tokens": opt["coordination_tokens"],
                               "review_tokens": opt["review_tokens"],
                               "basis_sha256": opt["basis_sha256"],
                               "eligible": not reasons and not gates, "reasons": reasons})
        eligible = [c for c in candidates if c["eligible"]]
        if eligible and not gates:
            chosen = min(eligible, key=lambda c: (c["estimated_total_tokens"], MODES.index(c["mode"])))
            selected = chosen["mode"]
            status = "candidate-for-approval"
        elif not gates:
            gates.append("no-supported-affordable-strategy")
    body = {"schema_version": 1, "project": project, "task_id": task_id,
            "task_sha256": digest(task), "budget_policy_sha256": digest(policy),
            "ledger_sha256": digest(rows), "request_sha256": digest(request),
            "status": status, "selected_mode": selected, "owner_role": plan["owner"],
            "reviewer_role": reviewer, "independent_review_required": review_required,
            "intelligence_profile": intelligence["profile"], "t0_operation": request["t0_operation"] if selected == "t0" else None,
            "context_paths": plan.get("context_paths", []) if selected else [],
            "options": candidates, "blockers": gates + (
                review_reasons if request["operation"] == "deterministic" else []),
            "owner_budget_status": owner_budget["status"],
            "review_budget_status": review_budget["status"] if review_budget is not None else None,
            "project_remaining_accounted_tokens": (policy["project_tokens"] - totals(rows)["accounted_tokens"]
                                                   if policy is not None else None),
            "authorization": "none", "reservation_created": False}
    return {"decision": body, "decision_sha256": digest(body),
            "limitations": "Advisory estimates only. Capability, scope and review availability are operator assertions. "
                           "Direct and virtual execution still consume native tokens and need approved accounting; "
                           "no current-session accounting or native cap is implemented here. "
                           "Revalidate the task, context, budget, actual model/effort and permissions before execution. "
                           "T0 covers only the selected read-only operation; any required independent review remains separate. "
                           "No lifecycle, policy, ledger or host changes."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--task-id", required=True)
    p.add_argument("--request", required=True)
    a = p.parse_args()
    try:
        output = advise(a.vault, a.project, a.task_id, read_export(a.request)[0])
    except (OSError, ValueError, KeyError, TypeError, AttributeError, UnicodeError, RecursionError):
        p.exit(2, "Delegation advice refused: invalid or inconsistent selected inputs\n")
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
