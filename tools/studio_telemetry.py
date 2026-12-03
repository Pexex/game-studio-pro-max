"""Read-only Codex v2 usage evidence from an operator-selected export.

No native connection, log discovery, inference, ledger mutation or authentication.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

MAX_BYTES = 1024 * 1024
MAX_EVENTS = 2000
MAX_TOKENS = 10**9
FIELDS = {"inputTokens": "input_tokens", "cachedInputTokens": "cached_input_tokens",
          "outputTokens": "output_tokens", "reasoningOutputTokens": "reasoning_tokens",
          "totalTokens": "total_tokens"}
KEYS = tuple(FIELDS.values())
IDENT = re.compile(r"[A-Za-z0-9_.:-]{1,128}\Z")
DISPATCH = re.compile(r"DSP-[0-9a-f]{64}\Z")


def object_without_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def integer(value):
    return type(value) is int and 0 <= value <= MAX_TOKENS


def normalize(value):
    if (not isinstance(value, dict) or not set(FIELDS) <= set(value)
            or set(value) - set(FIELDS) - {"cacheWriteInputTokens"}
            or any(not integer(v) for v in value.values())):
        raise ValueError("Unsupported or invalid token breakdown")
    # This version supports the subset accounting observed in Codex. Do not
    # silently map other provider cache-write semantics to the five-field ledger.
    if value.get("cacheWriteInputTokens", 0):
        raise ValueError("Nonzero cache-write accounting is not supported")
    row = {name: value[key] for key, name in FIELDS.items()}
    if (row["cached_input_tokens"] > row["input_tokens"]
            or row["reasoning_tokens"] > row["output_tokens"]
            or row["total_tokens"] != row["input_tokens"] + row["output_tokens"]):
        raise ValueError("Inconsistent token subsets or total")
    return row


def delta(current, previous):
    result = {k: current[k] - previous[k] for k in KEYS}
    if (any(v < 0 for v in result.values())
            or result["cached_input_tokens"] > result["input_tokens"]
            or result["reasoning_tokens"] > result["output_tokens"]):
        raise ValueError("Counters reset, decreased or have inconsistent deltas")
    return result


def read_export(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("Select a regular private export file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Export exceeds byte limit")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=object_without_duplicates), hashlib.sha256(raw).hexdigest()


def analyze(data, source_sha256):
    required = {"schema_version", "host", "dispatch_id", "thread_id", "client_version",
                "baseline", "session_stopped", "scope_confirmed", "events"}
    if (not isinstance(data, dict) or set(data) != required
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or data["host"] != "codex"
            or not isinstance(data["dispatch_id"], str) or not DISPATCH.fullmatch(data["dispatch_id"])
            or any(not isinstance(data[k], str) or not IDENT.fullmatch(data[k])
                   for k in ("thread_id", "client_version"))
            or any(type(data[k]) is not bool for k in ("session_stopped", "scope_confirmed"))
            or not isinstance(source_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", source_sha256)
            or not isinstance(data["events"], list) or not 1 <= len(data["events"]) <= MAX_EVENTS):
        raise ValueError("Invalid selected telemetry export")
    baseline = normalize(data["baseline"])
    previous = baseline
    last_seen = None
    duplicates = gaps = increments = 0
    for event in data["events"]:
        if not isinstance(event, dict) or set(event) != {"method", "params"} or event["method"] != "thread/tokenUsage/updated":
            raise ValueError("Export must contain selected v2 usage notifications only")
        p = event["params"]
        if (not isinstance(p, dict) or set(p) != {"threadId", "turnId", "tokenUsage"}
                or p["threadId"] != data["thread_id"] or not isinstance(p["turnId"], str)
                or not IDENT.fullmatch(p["turnId"])):
            raise ValueError("Mixed thread or invalid turn")
        usage = p["tokenUsage"]
        if (not isinstance(usage, dict) or not {"last", "total"} <= set(usage)
                or set(usage) - {"last", "total", "modelContextWindow"}
                or (usage.get("modelContextWindow") is not None and not integer(usage["modelContextWindow"]))):
            raise ValueError("Unsupported token usage schema")
        current, last = normalize(usage["total"]), normalize(usage["last"])
        step = delta(current, previous)
        signature = (p["turnId"], current, last)
        if not any(step.values()):
            # An identical repeated notification is not another request.
            # An initial baseline replay may have a nonzero historical last.
            if last_seen is not None and signature != last_seen:
                raise ValueError("Conflicting repeated cumulative snapshot")
            duplicates += 1
            last_seen = signature
            continue
        if any(last[k] > step[k] for k in KEYS):
            raise ValueError("Last increment exceeds cumulative advance")
        if step != last:
            gaps += 1
        increments += 1
        previous, last_seen = current, signature
    observed = delta(previous, baseline)
    reasons = []
    if gaps:
        reasons.append("missing-or-aggregated-increments")
    if not increments:
        reasons.append("no-positive-advance")
    if not data["scope_confirmed"]:
        reasons.append("dispatch-scope-unconfirmed")
    if not data["session_stopped"]:
        reasons.append("session-stop-unconfirmed")
    return {"schema_version": 1, "host": "codex", "dispatch_id": data["dispatch_id"],
            "thread_id": data["thread_id"], "client_version": data["client_version"],
            "source_sha256": source_sha256, "baseline": baseline, "final": previous,
            "observed_usage": observed, "usage_candidate": observed if not reasons else None,
            "coverage": {"events": len(data["events"]), "positive_advances": increments,
                         "duplicate_or_baseline_replays": duplicates, "gap_advances": gaps,
                         "scope_operator_confirmed": data["scope_confirmed"],
                         "stop_operator_confirmed": data["session_stopped"], "reasons": reasons},
            "status": "candidate-for-review" if not reasons else "incomplete",
            "authorization": "none", "ledger_changed": False,
            "limitations": "Operator-selected and attested thread interval only; no authenticated telemetry, request-count guarantee, parent/child aggregation, billing or hard generation cap."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("inspect-codex", help="Inspect an explicit private v2 notification export")
    cmd.add_argument("--input", type=Path, required=True)
    a = p.parse_args()
    try:
        data, source = read_export(a.input)
        result = analyze(data, source)
    except (OSError, ValueError, KeyError, TypeError, UnicodeError, RecursionError):
        p.exit(2, "Telemetry refused: invalid, unsupported or inconsistent selected export\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
