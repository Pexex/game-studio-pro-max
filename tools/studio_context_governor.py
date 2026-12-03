"""Opt-in limits for framework-generated context, not native token caps."""
import hashlib
import json

from tools.studio_checkpoint import digest

LIMITS = {"max_pack_chars": (1000, 200000), "max_brief_bytes": (1000, 524288),
          "max_sources": (1, 128), "max_result_bytes": (512, 524288)}
USAGE_KEYS = {"input_tokens", "output_tokens", "cached_input_tokens",
              "reasoning_tokens", "total_tokens"}


def validate_limits(value):
    if (not isinstance(value, dict) or set(value) != set(LIMITS)
            or any(type(value[k]) is not int or not low <= value[k] <= high
                   for k, (low, high) in LIMITS.items())):
        raise ValueError("Invalid context limits")
    return dict(value)


def result_template(dispatch_id):
    return {"dispatch_id": dispatch_id, "status": "partial", "summary": "",
            "files": [], "evidence": [], "decisions": [], "blockers": [], "next_step": "",
            "actual_model": None, "actual_effort": None,
            "usage": {k: None for k in sorted(USAGE_KEYS)}}


def render_brief(h):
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


def brief_from_packet(packet):
    c = packet["contract"]
    return render_brief({"role": c["role"], "write_paths": c["write_paths"],
                         "parallel_scope": c["parallel_scope"], "instructions": packet["instructions"],
                         "context": packet["context"]["context"],
                         "result_template": result_template(packet["dispatch_id"])})


def context_report(packet):
    c, pack = packet["contract"], packet["context"]
    limits = validate_limits(c["context_limits"])
    text = pack["context"]
    if (pack["context_chars"] != len(text) or c["context_chars"] != len(text)
            or c["context_sha256"] != digest(pack)
            or packet["dispatch_id"] != "DSP-" + digest(c)):
        raise ValueError("Inconsistent context pack or dispatch")
    entries = pack["manifest"]
    included = [row for row in entries if row["status"] == "included"]
    required = [row for row in entries if row["required"]]
    if any(row["status"] != "included" for row in required):
        raise ValueError("Required context source omitted")
    if len({row["key"] for row in entries}) != len(entries):
        raise ValueError("Duplicate source key")
    brief = brief_from_packet(packet)
    metrics = {"pack_chars": len(text), "pack_utf8_bytes": len(text.encode("utf-8")),
               "brief_chars": len(brief), "brief_utf8_bytes": len(brief.encode("utf-8")),
               "brief_sha256": hashlib.sha256(brief.encode("utf-8")).hexdigest(),
               "included_sources": len(included), "required_sources": len(required),
               "optional_included": len(included)-len(required),
               "optional_omitted": len(entries)-len(included),
               "included_duplicate_bodies": len(included)-len({r["sha256"] for r in included})}
    violations = [name for name, actual in (
        ("max_pack_chars", metrics["pack_chars"]),
        ("max_brief_bytes", metrics["brief_utf8_bytes"]),
        ("max_sources", metrics["included_sources"])) if actual > limits[name]]
    return {"status": "blocked" if violations else "within-framework-limits",
            "limits": limits, "metrics": metrics, "violations": violations,
            "native_overhead": None, "native_token_count": None,
            "limitations": "Counts only framework output. Host instructions, tool schemas, history and later reads are outside these limits."}


def require_context(packet):
    if "context_limits" not in packet["contract"]:
        return None
    report = context_report(packet)
    if report["violations"]:
        raise ValueError("Context Governor blocked: " + ", ".join(report["violations"]))
    return report


def result_bytes(result):
    return len(json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
