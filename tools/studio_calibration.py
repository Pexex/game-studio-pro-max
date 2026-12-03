"""Offline paired calibration of model, effort or execution strategy.

No native execution, policy edits, ledger changes, automatic routing or billing.
Inputs are explicitly selected operator-reviewed evidence, not authenticated logs.
"""
import argparse
import json
import re
from pathlib import Path
from statistics import median

from tools.studio_checkpoint import digest
from tools.studio_telemetry import read_export, MAX_TOKENS

HOSTS = ("codex", "claude", "antigravity")
STRATEGIES = {"single": ("owner",), "directed": ("director", "owner"),
              "reviewed": ("director", "owner", "reviewer")}
PHASES = ("director", "owner", "reviewer", "evaluation")
ID = re.compile(r"[A-Za-z0-9_.:/-]{1,100}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
MIN_PAIRS = 5
MAX_CASES = 20
MAX_REPEATS = 3


def ident(x):
    return isinstance(x, str) and ID.fullmatch(x) is not None


def sha(x):
    return isinstance(x, str) and SHA.fullmatch(x) is not None


def integer(x, low, high):
    return type(x) is int and low <= x <= high


def keys(x, expected):
    return isinstance(x, dict) and set(x) == set(expected.split())


def validate_spec(spec):
    if (not keys(spec, "schema_version host client_version axis controls_sha256 baseline candidate cases repeats")
            or type(spec["schema_version"]) is not int or spec["schema_version"] != 1
            or spec["host"] not in HOSTS or not ident(spec["client_version"])
            or spec["axis"] not in ("model", "effort", "strategy")
            or not sha(spec["controls_sha256"])
            or not integer(spec["repeats"], 1, MAX_REPEATS)
            or not isinstance(spec["cases"], list) or not 1 <= len(spec["cases"]) <= MAX_CASES):
        raise ValueError("Invalid calibration specification")
    for arm in ("baseline", "candidate"):
        v = spec[arm]
        if (not keys(v, "model effort strategy") or not ident(v["model"])
                or not ident(v["effort"]) or v["strategy"] not in STRATEGIES):
            raise ValueError("Invalid variant")
    if {k for k in spec["baseline"] if spec["baseline"][k] != spec["candidate"][k]} != {spec["axis"]}:
        raise ValueError("Change exactly one experimental dimension")
    seen, fixtures = set(), set()
    for c in spec["cases"]:
        if (not keys(c, "id fixture_sha256 rubric_sha256 criteria") or not ident(c["id"])
                or c["id"] in seen or not sha(c["fixture_sha256"]) or c["fixture_sha256"] in fixtures
                or not sha(c["rubric_sha256"])
                or not isinstance(c["criteria"], list) or not 1 <= len(c["criteria"]) <= 20
                or any(not ident(k) for k in c["criteria"]) or len(set(c["criteria"])) != len(c["criteria"])):
            raise ValueError("Invalid or duplicate matched case")
        seen.add(c["id"])
        fixtures.add(c["fixture_sha256"])
    return spec


def plan(spec):
    validate_spec(spec)
    trials = []
    for index, c in enumerate(spec["cases"]):
        for rep in range(1, spec["repeats"] + 1):
            arms = ("baseline", "candidate") if (index + rep) % 2 else ("candidate", "baseline")
            for arm in arms:
                trials.append({"trial_id": "CAL-" + digest([digest(spec), c["id"], rep, arm]),
                               "case_id": c["id"], "repeat": rep, "arm": arm})
    body = {"spec": spec, "trials": trials}
    return {"status": "planned-not-authorized", "plan": body, "plan_sha256": digest(body),
            "authorization": "none",
            "limitations": "Alternating proposed order is not randomization. Separately approve execution, budgets and actual native settings."}


def phase_usage(row):
    if not keys(row, "input_tokens cached_input_tokens output_tokens reasoning_tokens total_tokens requests"):
        raise ValueError("Invalid phase metrics")
    for k, v in row.items():
        if v is not None and not integer(v, 0, MAX_TOKENS):
            raise ValueError("Invalid phase counter")
    i, c, o, r, t = (row[k] for k in ("input_tokens", "cached_input_tokens", "output_tokens",
                                      "reasoning_tokens", "total_tokens"))
    if ((i is not None and c is not None and c > i)
            or (o is not None and r is not None and r > o)
            or (None not in (i, o, t) and i+o != t)
            or (row["requests"] == 0 and any(v not in (None, 0) for k,v in row.items() if k != "requests"))
            or (t == 0 and any(v not in (None, 0) for v in (i,c,o,r)))):
        raise ValueError("Inconsistent phase counters")
    return row


def validate_trial(row, trial, spec, case):
    if (not keys(row, "trial_id fixture_sha256 rubric_sha256 controls_sha256 evidence_sha256 approval_ref "
                     "scope_complete settings_match isolation_confirmed status criteria elapsed_seconds retries phases")
            or row["trial_id"] != trial["trial_id"]
            or row["fixture_sha256"] != case["fixture_sha256"]
            or row["rubric_sha256"] != case["rubric_sha256"]
            or row["controls_sha256"] != spec["controls_sha256"]
            or not sha(row["evidence_sha256"]) or not ident(row["approval_ref"])
            or any(type(row[k]) is not bool for k in ("scope_complete", "settings_match", "isolation_confirmed"))
            or row["status"] not in ("completed", "failed", "abandoned")
            or not isinstance(row["criteria"], dict) or set(row["criteria"]) != set(case["criteria"])
            or any(v is not None and type(v) is not bool for v in row["criteria"].values())
            or (row["elapsed_seconds"] is not None and not integer(row["elapsed_seconds"], 0, 86400))
            or (row["retries"] is not None and not integer(row["retries"], 0, 100))
            or not isinstance(row["phases"], dict) or set(row["phases"]) != set(PHASES)):
        raise ValueError("Trial does not match predeclared evidence contract")
    required = STRATEGIES[spec[trial["arm"]]["strategy"]]
    phases = {k: phase_usage(v) for k, v in row["phases"].items()}
    # Non-participating phases must explicitly report zero, not hide overhead.
    for k in ("director", "owner", "reviewer"):
        if k not in required and any(v != 0 for v in phases[k].values()):
            raise ValueError("Unexpected or unknown phase outside declared strategy")
    if row["status"] == "completed" and any(phases[k]["requests"] == 0 or phases[k]["total_tokens"] == 0 for k in required):
        raise ValueError("Completed native phase cannot claim zero requests")
    total = lambda key: (sum(p[key] for p in phases.values())
                         if all(p[key] is not None for p in phases.values()) else None)
    reasons = [k for k in ("scope_complete", "settings_match", "isolation_confirmed") if not row[k]]
    if any(v is None for v in row["criteria"].values()):
        reasons.append("rubric-incomplete")
    if total("total_tokens") is None:
        reasons.append("usage-incomplete")
    return {"accepted": row["status"] == "completed" and all(v is True for v in row["criteria"].values()),
            "status": row["status"], "issues": reasons, "tokens": total("total_tokens"),
            "input_tokens": total("input_tokens"), "cached_input_tokens": total("cached_input_tokens"),
            "output_tokens": total("output_tokens"), "reasoning_tokens": total("reasoning_tokens"),
            "requests": total("requests"), "elapsed_seconds": row["elapsed_seconds"], "retries": row["retries"],
            "coordination_tokens": (None if any(phases[k]["total_tokens"] is None for k in ("director","reviewer","evaluation"))
                                     else sum(phases[k]["total_tokens"] for k in ("director","reviewer","evaluation")))}


def summarize(rows):
    def metric(k):
        values = [r[k] for r in rows]
        return {"observed_runs": sum(v is not None for v in values),
                "sum": sum(values) if values and None not in values else None,
                "median": median(values) if values and None not in values else None}
    return {"runs": len(rows), "accepted": sum(r["accepted"] for r in rows),
            "failed_or_abandoned": sum(r["status"] != "completed" for r in rows),
            "with_issues": sum(bool(r["issues"]) for r in rows),
            **{k: metric(k) for k in ("tokens", "input_tokens", "cached_input_tokens", "output_tokens",
                                     "reasoning_tokens", "requests", "elapsed_seconds", "retries", "coordination_tokens")}}


def evaluate(spec, observations):
    p = plan(spec)
    if (not keys(observations, "schema_version plan_sha256 trials")
            or type(observations["schema_version"]) is not int or observations["schema_version"] != 1
            or observations["plan_sha256"] != p["plan_sha256"]
            or not isinstance(observations["trials"], list)
            or len(observations["trials"]) > len(p["plan"]["trials"])):
        raise ValueError("Invalid calibration observation set")
    expected = {t["trial_id"]: t for t in p["plan"]["trials"]}
    cases = {c["id"]: c for c in spec["cases"]}
    seen, evidence, pairs = set(), set(), {}
    arms = {"baseline": [], "candidate": []}
    for row in observations["trials"]:
        tid = row["trial_id"]
        if tid not in expected or tid in seen or row["evidence_sha256"] in evidence:
            raise ValueError("Unexpected, duplicate or reused trial evidence")
        trial = expected[tid]
        result = validate_trial(row, trial, spec, cases[trial["case_id"]])
        seen.add(tid)
        evidence.add(row["evidence_sha256"])
        arms[trial["arm"]].append(result)
        pairs.setdefault((trial["case_id"], trial["repeat"]), {})[trial["arm"]] = result
    matched = [v for v in pairs.values() if set(v) == {"baseline", "candidate"}]
    stats = {arm: summarize(rows) for arm, rows in arms.items()}
    reasons = []
    if len(seen) != len(expected):
        reasons.append("missing-planned-trials")
    if len(matched) < MIN_PAIRS or len({k[0] for k,v in pairs.items() if set(v)=={"baseline","candidate"}}) < MIN_PAIRS:
        reasons.append("insufficient-distinct-matched-cases")
    if any(r["issues"] for rows in arms.values() for r in rows):
        reasons.append("incomplete-or-unverified-evidence")
    if any(not r["accepted"] for rows in arms.values() for r in rows):
        reasons.append("quality-gate-not-met")
    if any(r["retries"] is None for rows in arms.values() for r in rows):
        reasons.append("retry-metrics-incomplete")
    if any(r["requests"] is None or r["elapsed_seconds"] is None for rows in arms.values() for r in rows):
        reasons.append("operational-metrics-incomplete")
    before, after = (stats[k]["tokens"]["sum"] for k in ("baseline", "candidate"))
    reduction = None if reasons or before in (None, 0) or after is None else round(100*(before-after)/before, 2)
    if not reasons:
        if reduction is None or reduction < 20:
            reasons.append("reduction-below-20-percent")
        if any(v["candidate"]["tokens"] > v["baseline"]["tokens"] or
               v["candidate"]["retries"] > v["baseline"]["retries"] for v in matched):
            reasons.append("paired-token-or-retry-regression")
    return {"plan_sha256": p["plan_sha256"], "planned_trials": len(expected),
            "observed_trials": len(seen), "matched_pairs": len(matched), "arms": stats,
            "observed_reduction_percent": reduction,
            "status": "candidate-for-further-reviewed-pilot" if not reasons else "no-promotion",
            "reasons": reasons, "authorization": "none", "policy_changed": False,
            "limitations": "Operator-reviewed matched observations, not authenticated usage, statistical proof or billing. No automatic ranking, downgrade or policy changes."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("plan", "report"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--spec", required=True, type=Path)
        if name == "report":
            cmd.add_argument("--observations", required=True, type=Path)
    a = p.parse_args()
    try:
        spec, _ = read_export(a.spec)
        result = plan(spec) if a.command == "plan" else evaluate(spec, read_export(a.observations)[0])
    except (OSError, ValueError, KeyError, TypeError, AttributeError, UnicodeError, RecursionError):
        p.exit(2, "Calibration refused: invalid or inconsistent selected evidence\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
