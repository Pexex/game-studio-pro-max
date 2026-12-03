"""Select an explicitly supplied native model/effort pair, without invoking inference."""
import json
import re

HOSTS = ("codex", "claude", "antigravity")
EFFORTS = {"low": 1, "medium": 2, "high": 3, "maximum": 4}


def select(profile, inventory_json):
    if profile["profile"] == "T0" or profile["action"] == "stop-and-escalate":
        return profile
    if not isinstance(inventory_json, str) or len(inventory_json) > 12000:
        raise ValueError("Invalid inventory size")
    inventory = json.loads(inventory_json)
    if not isinstance(inventory, dict) or set(inventory) != {"host", "pairs"}:
        raise ValueError("Invalid inventory schema")
    if inventory["host"] != profile["host"] or inventory["host"] not in HOSTS:
        raise ValueError("Inventory must belong to current native host")
    pairs = inventory["pairs"]
    if not isinstance(pairs, list) or not 1 <= len(pairs) <= 64:
        raise ValueError("Expected 1–64 native model/effort pairs")
    eligible, seen = [], set()
    required = int(profile["profile"][1:])
    for row in pairs:
        if not isinstance(row, dict) or set(row) != {"model", "effort", "tier", "effort_rank", "cost_rank", "available", "authorized", "included"}:
            raise ValueError("Invalid model/effort pair")
        for key in ("model", "effort"):
            if not isinstance(row[key], str) or not re.fullmatch(r"[A-Za-z0-9_.:/-]{1,100}", row[key]):
                raise ValueError("Invalid native identifier")
        for key, maximum in (("tier", 4), ("effort_rank", 4), ("cost_rank", 100)):
            if type(row[key]) is not int or not 1 <= row[key] <= maximum:
                raise ValueError("Invalid pair rank")
        if any(type(row[k]) is not bool for k in ("available", "authorized", "included")):
            raise ValueError("Invalid availability flags")
        key = (row["model"], row["effort"])
        if key in seen:
            raise ValueError("Duplicate model/effort pair")
        seen.add(key)
        if row["available"] and row["authorized"] and row["included"] and row["tier"] >= required:
            eligible.append(row)
    result = dict(profile)
    if not eligible:
        result.update(action="stop-and-request-capability", approval_required=True,
                      model_selection="no-eligible-native-pair")
        return result
    # Tier describes the joint model/effort capability, not the model alone.
    # Prefer the locally estimated cheapest sufficient pair, then less reasoning.
    best = min(eligible, key=lambda r: (r["cost_rank"], r["effort_rank"], r["tier"], r["model"], r["effort"]))
    result.update(model=best["model"], native_effort=best["effort"],
                  model_selection="caller-inventory-recommendation",
                  pair_tier=best["tier"], relative_cost_rank=best["cost_rank"],
                  limitations="Inventory and capability ranks are caller assertions, not verified host availability or measured costs. Native host must confirm and apply the pair. No inference or configuration changed.")
    return result
