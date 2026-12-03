"""Portable, supervised native-host handoffs and operator-observed result receipts.

No process launch, API call, native session discovery or permission enforcement.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

from tools.studio_budget import state, identifier
from tools.studio_checkpoint import digest
from tools.studio_dispatch import native_preview, inspect_payload, USAGE_KEYS
from tools.studio_intelligence import ROOT
from tools.studio_memory import required_sources
from tools.studio_native_catalog import read_json, catalog_keys, validate_pair, MAX_BYTES
from tools.studio_pack import safe_file
from tools.studio_parallel import active_slots
from tools.studio_runtime import check_bundle, result_preview
from tools.studio_tasks import task_path, read, blockers

SOURCES = ("native-ui", "native-log", "unavailable")
SESSION = re.compile(r"[A-Za-z0-9_.:-]{1,100}")


def envelope(kind, body):
    result = {"kind": kind, "body": body, "sha256": digest(body), "authorization": "none"}
    if len(json.dumps(result, ensure_ascii=False, indent=2).encode("utf-8")) > MAX_BYTES:
        raise ValueError("Bridge envelope exceeds portable JSON limit")
    return result


def unpack(value, kind):
    if (not isinstance(value, dict) or set(value) != {"kind", "body", "sha256", "authorization"}
            or value["kind"] != kind or value["authorization"] != "none"
            or value["sha256"] != digest(value["body"])):
        raise ValueError("Inconsistent bridge envelope")
    return value["body"]


def outstanding(vault, project, bundle, dispatch_id):
    wave = check_bundle(bundle, project)
    if not identifier(dispatch_id, "DSP-", 64):
        raise ValueError("Invalid dispatch ID")
    packets = [p for p in wave["packets"] if p["dispatch_id"] == dispatch_id]
    if len(packets) != 1:
        raise ValueError("Dispatch must identify one wave packet")
    packet = packets[0]
    c = packet["contract"]
    if (packet["status"] != "awaiting-native-confirmation" or packet["authorization"] != "none"
            or dispatch_id != "DSP-" + digest(c) or c["project"] != project
            or c["context_sha256"] != digest(packet["context"])):
        raise ValueError("Inconsistent dispatch")
    policy, rows = state(vault, project)
    active_slots(vault, project, rows)
    matches = [r for r in rows if r["dispatch_id"] == dispatch_id and r["status"] == "reserved"]
    if len(matches) != 1:
        raise ValueError("One outstanding reservation required")
    row = matches[0]
    if (any(row[k] != c[k] for k in ("task_id", "phase", "role", "model", "effort"))
            or row["reserved_tokens"] != c["budget"]["reservation_tokens"]):
        raise ValueError("Reservation does not match dispatch")
    task = read(task_path(vault, project, c["task_id"]))
    if digest(task) != c["task_sha256"] or blockers(vault, project, task):
        raise ValueError("Task changed; reconcile reservation")
    return packet, row, task, policy


def recheck_sources(vault, project, packet, task, root):
    project_root = task_path(vault, project, task["id"]).parent.parent
    memory = required_sources(project_root, task["plan"])
    for item in packet["context"]["manifest"]:
        if item["status"] != "included":
            continue
        scope, rel = item["key"].split(":", 1)
        if scope == "plan":
            continue  # task revision is checked separately
        if scope == "memory":
            content = memory[rel]
        elif scope in ("studio", "vault"):
            path = safe_file(root if scope == "studio" else project_root, rel)
            if path.stat().st_size > 65536:
                raise ValueError("Context source exceeds limit")
            content = path.read_text(encoding="utf-8")
        else:
            raise ValueError("Unknown context source")
        if hashlib.sha256(content.encode("utf-8")).hexdigest() != item["sha256"]:
            raise ValueError("Included context changed; reconcile reservation")


def handoff(vault, project, bundle, dispatch_id, *, catalog, policy, root=ROOT):
    packet, row, task, budget_policy = outstanding(vault, project, bundle, dispatch_id)
    c = packet["contract"]
    if (digest(budget_policy) != c["budget"]["policy_sha256"]
            or digest(policy) != c["policy_sha256"] or digest(catalog) != c["catalog_sha256"]
            or (c["model"], c["effort"]) not in catalog_keys(catalog, c["host"])):
        raise ValueError("Reserved policy or native catalog changed/expired; reconcile before launch")
    recheck_sources(vault, project, packet, task, root)
    preview = native_preview(c["host"], c["role"], c["model"], c["effort"])
    template = {"dispatch_id": dispatch_id, "status": "partial", "summary": "",
                "files": [], "evidence": [], "decisions": [], "blockers": [], "next_step": "",
                "actual_model": None, "actual_effort": None,
                "usage": {k: None for k in sorted(USAGE_KEYS)}}
    body = {"schema_version": 1, "project": project, "wave_sha256": bundle["wave_sha256"],
            "reservation_sha256": digest(row), "dispatch_id": dispatch_id,
            "host": c["host"], "role": c["role"], "agent": preview["agent"],
            "requested_pair": {"model": c["model"], "effort": c["effort"]},
            "native_preview": preview, "write_paths": c["write_paths"],
            "parallel_scope": c["parallel_scope"], "reservation_tokens": row["reserved_tokens"],
            "instructions": packet["instructions"], "context": packet["context"]["context"],
            "result_template": template,
            "operator_steps": [
                "Use the installed role in a fresh isolated native session, not the entire parent history.",
                "Confirm the active account includes this exact model/effort without additional paid usage.",
                "Confirm actual permissions and isolation; if the exact pair or scope is unavailable, stop.",
                "Record observed session settings using a private local session reference, not credentials.",
                "Stop the native session before collecting final observations and settling."
            ],
            "limitations": "Portable manual handoff only. Requested settings are not applied. No native command, session or quota verified."}
    return envelope("native-handoff", body)


def specialist_brief(vault, project, bundle, dispatch_id, *, catalog, policy, root=ROOT):
    """Project the revalidated, reserved handoff into a single worker-facing brief.

    The full handoff/session protocol remains with the controller. No permission,
    launch, state change or token-limit enforcement is implied by the brief.
    """
    record = handoff(vault, project, bundle, dispatch_id, catalog=catalog, policy=policy, root=root)
    h = record["body"]
    scope = {"write_paths": h["write_paths"], "parallel_scope": h["parallel_scope"]}
    compact = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return "\n".join([
        "Specialist assignment: " + h["role"],
        "Complete only this assignment; return one result JSON to the controller.",
        "The controller handles status, reservations, telemetry and session administration. "
        "Do not discover administrative tools, change task status, or re-read the full dispatch/wave/handoff envelope. "
        "Use only necessary approved evidence; report blockers rather than expand scope.",
        h["instructions"],
        "Approved-scope proposal (host permissions still required): " + compact(scope),
        "BEGIN SELECTED CONTEXT",
        h["context"],
        "END SELECTED CONTEXT",
        "Result JSON template (fill substantive fields; leave unobserved settings/usage null):",
        compact(h["result_template"]),
        ""
    ])



def validate_observation(value, *, end=False):
    keys = {"host", "session_ref", "model", "effort", "settings_source"}
    keys |= {"stopped", "usage", "usage_source"} if end else {"included_usage_confirmed", "permissions_confirmed"}
    if (not isinstance(value, dict) or set(value) != keys
            or not isinstance(value["session_ref"], str) or not SESSION.fullmatch(value["session_ref"])
            or value["settings_source"] not in SOURCES):
        raise ValueError("Invalid operator observation")
    pair = {"model": value["model"], "effort": value["effort"]}
    if value["settings_source"] == "unavailable":
        if not end or any(v is not None for v in pair.values()):
            raise ValueError("Unobserved settings must be null; launch requires observed pair")
    else:
        validate_pair(pair)
    if not end:
        if value["included_usage_confirmed"] is not True or value["permissions_confirmed"] is not True:
            raise ValueError("Operator must confirm included usage and permissions")
    else:
        usage = value["usage"]
        if (value["stopped"] is not True or value["usage_source"] not in SOURCES
                or not isinstance(usage, dict) or set(usage) != USAGE_KEYS
                or any(v is not None and (type(v) is not int or not 0 <= v <= 10**9) for v in usage.values())
                or (value["usage_source"] == "unavailable" and any(v is not None for v in usage.values()))):
            raise ValueError("Stopped session and valid observed or null usage required")
    return value


def bind_session(vault, project, bundle, handoff_record, observation, *, actor, confirm_sha256,
                 catalog, policy, root=ROOT):
    body = unpack(handoff_record, "native-handoff")
    if actor != "executive-producer" or confirm_sha256 != handoff_record["sha256"]:
        raise ValueError("Explicit producer confirmation of exact handoff required")
    fresh = handoff(vault, project, bundle, body["dispatch_id"], catalog=catalog, policy=policy, root=root)
    if fresh != handoff_record:
        raise ValueError("Handoff changed; reconcile before binding")
    obs = validate_observation(observation)
    if obs["host"] != body["host"] or any(obs[k] != body["requested_pair"][k] for k in ("model", "effort")):
        raise ValueError("Observed host/model/effort mismatch; stop and reconcile")
    return envelope("native-session", {"schema_version": 1, "project": project,
                    "wave_sha256": bundle["wave_sha256"], "dispatch_id": body["dispatch_id"],
                    "handoff_sha256": handoff_record["sha256"],
                    "reservation_sha256": body["reservation_sha256"], "observation": obs,
                    "limitations": "Operator-attested session reference, not authenticated host telemetry or a launch receipt."})


def collect(vault, project, bundle, handoff_record, session_record, specialist_result, observation):
    h = unpack(handoff_record, "native-handoff")
    s = unpack(session_record, "native-session")
    packet, row, _, _ = outstanding(vault, project, bundle, h["dispatch_id"])
    if (h["project"] != project or s["project"] != project
            or h["wave_sha256"] != bundle["wave_sha256"] or s["wave_sha256"] != bundle["wave_sha256"]
            or s["handoff_sha256"] != handoff_record["sha256"]
            or s["dispatch_id"] != h["dispatch_id"]
            or h["reservation_sha256"] != digest(row) or s["reservation_sha256"] != digest(row)):
        raise ValueError("Session is not bound to this outstanding dispatch")
    c = packet["contract"]
    if (h["schema_version"] != 1 or s["schema_version"] != 1
            or h["host"] != c["host"] or h["role"] != c["role"]
            or h["requested_pair"] != {"model": c["model"], "effort": c["effort"]}
            or h["native_preview"] != native_preview(c["host"], c["role"], c["model"], c["effort"])
            or h["instructions"] != packet["instructions"]
            or h["context"] != packet["context"]["context"]
            or h["write_paths"] != c["write_paths"] or h["parallel_scope"] != c["parallel_scope"]
            or h["reservation_tokens"] != row["reserved_tokens"]):
        raise ValueError("Handoff does not match reserved packet")
    start = validate_observation(s["observation"])
    end = validate_observation(observation, end=True)
    if (start["host"] != c["host"] or end["host"] != c["host"]
            or start["session_ref"] != end["session_ref"]
            or any(start[k] != c[k] for k in ("model", "effort"))):
        raise ValueError("Session or host mismatch")
    if not isinstance(specialist_result, dict) or specialist_result.get("dispatch_id") != h["dispatch_id"]:
        raise ValueError("Specialist result dispatch mismatch")
    # Validate the original structure before replacing untrusted telemetry fields.
    inspect_payload(packet, specialist_result)
    # Agent self-reports are not telemetry. Preserve the original digest and
    # replace model/effort/usage with the separately supplied operator observation.
    normalized = dict(specialist_result, actual_model=end["model"], actual_effort=end["effort"], usage=end["usage"])
    checked = result_preview(vault, project, bundle, normalized)
    discrepancies = [k for k, field in (("actual_model", "model"), ("actual_effort", "effort"))
                     if specialist_result.get(k) is not None and specialist_result[k] != end[field]]
    claimed_usage = specialist_result.get("usage")
    if isinstance(claimed_usage, dict):
        discrepancies += ["usage." + k for k in sorted(USAGE_KEYS)
                          if claimed_usage.get(k) is not None and claimed_usage[k] != end["usage"][k]]
    return envelope("native-result", {"schema_version": 1, "project": project,
                    "wave_sha256": bundle["wave_sha256"], "session_sha256": session_record["sha256"],
                    "specialist_result_sha256": digest(specialist_result), "observation": end,
                    "normalized_result": normalized, "inspection": checked,
                    "claim_discrepancies": discrepancies,
                    "limitations": "Operator-observed values only, not verified telemetry. Inspect discrepancies and actual evidence before using runtime settlement. No state change."})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault", required=True)
    p.add_argument("--project", required=True)
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("handoff", "brief", "bind-session", "collect"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--wave", type=Path, required=True)
        if name in ("handoff", "brief", "bind-session"):
            cmd.add_argument("--catalog", type=Path, required=True)
            cmd.add_argument("--policy", type=Path, required=True)
        if name in ("handoff", "brief"):
            cmd.add_argument("--dispatch-id", required=True)
        else:
            cmd.add_argument("--handoff", type=Path, required=True)
            cmd.add_argument("--observation", type=Path, required=True)
        if name == "bind-session":
            cmd.add_argument("--actor", required=True)
            cmd.add_argument("--confirm-sha256", required=True)
        if name == "collect":
            cmd.add_argument("--session", type=Path, required=True)
            cmd.add_argument("--result", type=Path, required=True)
    a = p.parse_args()
    try:
        bundle = read_json(a.wave)
        if a.command in ("handoff", "brief"):
            export = handoff if a.command == "handoff" else specialist_brief
            output = export(a.vault, a.project, bundle, a.dispatch_id,
                            catalog=read_json(a.catalog), policy=read_json(a.policy))
        elif a.command == "bind-session":
            output = bind_session(a.vault, a.project, bundle, read_json(a.handoff), read_json(a.observation),
                                  actor=a.actor, confirm_sha256=a.confirm_sha256,
                                  catalog=read_json(a.catalog), policy=read_json(a.policy))
        else:
            output = collect(a.vault, a.project, bundle, read_json(a.handoff), read_json(a.session),
                             read_json(a.result), read_json(a.observation))
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        p.exit(2, "Native bridge refused: %s\n" % exc)
    if a.command == "brief":
        print(output, end="")
    else:
        print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
