"""Deterministic intelligence recommendations; never invoke a model or change host settings."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOSTS = ("codex", "claude", "antigravity")
COMPLEXITY = {"routine": 1, "standard": 2, "complex": 3, "critical": 4}
RISK = {"low": 1, "medium": 2, "high": 3, "critical": 4}
OPERATIONS = ("design", "implement", "review", "summarize", "deterministic")


def recommend(role, host, operation, complexity, risk, *, failures=0,
              cross_domain=False, uncertain=False, material=False, root=ROOT):
    policy = json.loads((Path(root) / "core/agents/intelligence.json").read_text(encoding="utf-8"))
    if policy["schema_version"] != 1 or role not in policy["role_defaults"]:
        raise ValueError("Unknown policy or role")
    if host not in HOSTS or operation not in OPERATIONS or complexity not in COMPLEXITY or risk not in RISK:
        raise ValueError("Unknown routing dimension")
    if type(failures) is not int or not 0 <= failures <= 3:
        raise ValueError("Invalid failure count")
    if any(type(x) is not bool for x in (cross_domain, uncertain, material)):
        raise ValueError("Expected boolean routing flags")
    reasons = []
    if operation == "deterministic":
        return {"profile": "T0", "host": host, "role": role, "model": None,
                "reasoning": "none", "action": "use-reviewed-local-tool",
                "approval_required": material or risk in ("high", "critical"),
                "authorization": "none",
                "limitations": "Only if an existing deterministic tool covers the operation; otherwise reclassify. Results still require risk-appropriate review."}
    # Role defaults guide normal work, not a permanent minimum for routine tasks.
    baseline = policy["role_defaults"][role]
    level = max(COMPLEXITY[complexity], RISK[risk])
    if complexity == "standard" and operation in ("design", "implement", "review"):
        level = max(level, baseline)
    reasons.append("complexity and consequence floor")
    if cross_domain or uncertain:
        level = max(level, 3)
        reasons.append("cross-domain dependency or unresolved uncertainty")
    if material or operation == "review":
        level = max(level, 2)
        reasons.append("material change or independent review")
    if failures:
        level = min(4, level + 1)
        reasons.append("previous unsuccessful attempt; inspect evidence before retry")
    profile = policy["profiles"][level]
    stop = failures >= 2
    return {"profile": profile["id"], "host": host, "role": role,
            "model": None, "model_selection": "resolve-in-native-host",
            "reasoning": profile["effort"], "reasoning_is_advisory": True,
            "context_budget_chars": profile["context_chars"],
            "output_target_chars": profile["output_chars"],
            "action": "stop-and-escalate" if stop else "propose-native-delegation",
            "approval_required": material or level >= 3 or stop,
            "independent_review_required": material or risk in ("high", "critical"),
            "reasons": reasons, "authorization": "none",
            "fallback": "Use an already-authorized native model only if it meets the profile; otherwise ask the director. Never silently downgrade or enable paid inference.",
            "limitations": "No model availability, quota or reasoning control verified. Character targets are not token limits. Required evidence must not be truncated."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--role", required=True)
    p.add_argument("--host", choices=HOSTS, required=True)
    p.add_argument("--operation", choices=OPERATIONS, required=True)
    p.add_argument("--complexity", choices=COMPLEXITY, required=True)
    p.add_argument("--risk", choices=RISK, required=True)
    p.add_argument("--failures", type=int, default=0)
    for flag in ("cross-domain", "uncertain", "material"):
        p.add_argument("--" + flag, action="store_true")
    p.add_argument("--inventory", type=Path, help="Explicit current-host model/effort inventory JSON")
    p.add_argument("--catalog", type=Path, help="Recently observed native picker snapshot")
    p.add_argument("--policy", type=Path, help="Local model/effort capability and inclusion policy")
    a = p.parse_args()
    try:
        inventory, catalog, policy = a.inventory, a.catalog, a.policy
        del a.inventory, a.catalog, a.policy
        if (catalog is None) != (policy is None) or (inventory is not None and catalog is not None):
            raise ValueError("Use either inventory or catalog plus policy")
        result = recommend(**vars(a))
        if catalog is not None:
            from tools.studio_native_catalog import read_json, resolve
            result = resolve(result, read_json(catalog), read_json(policy))
        elif inventory is not None:
            from tools.studio_model_registry import select
            with inventory.open('r', encoding='utf-8') as stream:
                result = select(result, stream.read(12001))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.exit(2, "Error: %s\n" % exc)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
