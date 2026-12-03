"""Explicit per-process MCP exposure selection; no native configuration writes."""
import hashlib
import json


def select_tools(tools, allowed=None):
    names = {t["name"] for t in tools}
    if len(names) != len(tools):
        raise ValueError("Duplicate server tool definition")
    if allowed is None:
        return tuple(tools)
    if (not isinstance(allowed, (list, tuple)) or len(allowed) > len(tools)
            or any(not isinstance(n, str) or n not in names for n in allowed)
            or len(set(allowed)) != len(allowed)):
        raise ValueError("Unknown or duplicate tool selection")
    selected = set(allowed)
    return tuple(t for t in tools if t["name"] in selected)


def exposure_report(tools, allowed=None):
    selected = select_tools(tools, allowed)
    def serialize(rows):
        return json.dumps({"tools": rows}, ensure_ascii=False,
                          separators=(",", ":"), sort_keys=True).encode("utf-8")
    before, after = serialize(tools), serialize(selected)
    return {"status": "preview", "mode": "legacy-all" if allowed is None else "explicit",
            "available_count": len(tools), "selected_count": len(selected),
            "selected_names": [t["name"] for t in selected],
            "omitted_names": [t["name"] for t in tools if t["name"] not in {s["name"] for s in selected}],
            "full_schema_bytes": len(before), "selected_schema_bytes": len(after),
            "schema_bytes_removed": len(before)-len(after),
            "selection_sha256": hashlib.sha256(after).hexdigest(),
            "authorization": "none", "native_context_bytes": None, "native_tokens": None,
            "limitations": "Framework MCP tools/list payload only, not native model context. No native settings changed."}
