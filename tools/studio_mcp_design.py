"""Read-only, bounded views of the framework's design library."""
import hashlib
import json
from pathlib import Path
import re

from tools.studio_atlas import search
from tools.studio_composer import compose
from tools.studio_director import ROUTES
from tools.studio_integrate import plan
from tools.studio_pack import safe_file

DESIGN_NAMES = frozenset(("studio_atlas", "studio_compose", "studio_integrate", "studio_reference"))
PREFIXES = {"mechanics": "vault/04-Patterns/Mechanics/",
            "genres": "vault/08-Templates/Genres/",
            "styles": "vault/08-Templates/Styles/"}


def read_json(root, relative, version=1):
    path = Path(root)
    for part in relative.split("/"):
        path = path / part
        if path.is_symlink():
            raise ValueError("Symlink library rejected")
    with path.open("rb") as stream:
        raw = stream.read(1048577)
    if len(raw) > 1048576:
        raise ValueError("Library exceeds size limit")
    value = json.loads(raw.decode("utf-8"))
    if not isinstance(value, dict) or value.get("schema_version") != version:
        raise ValueError("Unknown library schema")
    return value


def read_catalog(root):
    return read_json(root, "core/library/catalog.json")


def paginate(rows, args):
    limit, offset = args.get("limit", 5), args.get("offset", 0)
    return {"items": rows[offset:offset + limit], "total": len(rows),
            "next_offset": offset + limit if offset + limit < len(rows) else None}


def reference(root, args):
    kind, identifier = args["kind"], args["id"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identifier):
        raise ValueError("Invalid reference ID")
    if kind in PREFIXES:
        rows = [row for row in read_catalog(root)[kind] if row["id"] == identifier]
        relative = PREFIXES[kind] + identifier + ".md"
        if len(rows) != 1 or rows[0]["path"] != relative:
            raise ValueError("Unknown or inconsistent reference")
    elif kind == "skills":
        relative = ".agents/skills/" + identifier + "/SKILL.md"
    elif kind == "roles":
        registry = read_json(root, "core/agents/registry.json", "1.0")
        if sum(row["id"] == identifier for row in registry["roles"]) != 1:
            raise ValueError("Unknown role")
        relative = "core/agents/" + identifier + ".md"
    else:
        raise ValueError("Unknown reference kind")
    with safe_file(root, relative).open("rb") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError("Reference exceeds size limit")
    digest = hashlib.sha256(raw).hexdigest()
    if args.get("expected_sha256", digest) != digest:
        raise ValueError("Reference changed; restart pagination")
    body = raw.decode("utf-8")
    offset, limit = args.get("offset", 0), args.get("chars", 4000)
    if offset > len(body):
        raise ValueError("Reference offset outside body")
    end = min(offset + limit, len(body))
    return {"kind": kind, "id": identifier, "path": relative, "sha256": digest,
            "offset": offset, "total_chars": len(body), "text": body[offset:end],
            "next_offset": end if end < len(body) else None, "authorization": "none"}


def review_rows(composition):
    return (
        [dict(row, kind="missing-dependency") for row in composition["missing_dependencies"]]
        + [dict(row, kind="mechanic-review") for row in composition["review_warnings"]]
        + [dict(row, kind="style-review") for row in composition["style_reviews"]]
        + [{"kind": "style-gate", "id": row["id"], "principle": row["principle"],
            "gate": row["gate"]} for row in composition["styles"]]
    )


def resources(composition, integration=None):
    rows = [{"kind": "role", "id": r, "path": "core/agents/" + r + ".md"}
            for r in composition["roles"]]
    rows += [{"kind": "skill", "id": s, "path": ".agents/skills/" + s + "/SKILL.md"}
             for s in composition["skills"]]
    rows += [{"kind": "pattern", "id": t["id"], "path": t["pattern"]}
             for t in composition["suggested_order"]]
    if integration is not None:
        rows += [{"kind": "component", "path": p} for p in integration["component_files"]]
        rows += [{"kind": "reference-file", "path": p} for p in integration["reference_files"]]
        rows += [{"kind": "reference-test", "path": p, "command": cmd}
                 for p, cmd in zip(integration["reference_tests"], integration["reference_test_commands"])]
        rows += [{"kind": "reference-demo", "path": p} for p in integration["reference_demos"]]
        rows += [{"kind": "shared-component", **r} for r in integration["shared_components"]]
        rows += [{"kind": "changed-evidence-file", "path": p}
                 for p in integration["evidence"]["changed_files"]]
    return rows


def proposal(root, name, args):
    catalog = read_catalog(root)
    selected, genres, styles = (args.get(k, []) for k in ("mechanics", "genres", "styles"))
    exclude = args.get("exclude", [])
    add = args.get("add_dependencies", True)
    integration = None
    if name == "studio_integrate":
        integration = plan(root, catalog, read_json(root, "core/library/implementations.json"),
                           read_json(root, "core/library/godot_evidence.json"),
                           selected, genres, styles, exclude, add)
        composition = integration["composition"]
    else:
        composition = compose(catalog, ROUTES, selected, genres[0] if genres else None,
                              exclude, add, extra_genres=genres[1:], styles=styles)
    source = integration if integration is not None else composition
    digest = hashlib.sha256(json.dumps(source, sort_keys=True, ensure_ascii=False,
                                      separators=(",", ":")).encode("utf-8")).hexdigest()
    if args.get("expected_sha256", digest) != digest:
        raise ValueError("Proposal changed; restart pagination")
    tasks = integration["tasks"] if integration is not None else composition["suggested_order"]
    reviews = review_rows(composition)
    files = resources(composition, integration)
    view = args.get("view", "tasks")
    rows = {"tasks": tasks, "reviews": reviews, "resources": files}[view]
    response = {
        "status": "proposal", "authorization": "none", "approval_required": True,
        "sha256": digest, "view": view, "genres": composition["genres"],
        "styles": [s["id"] for s in composition["styles"]],
        "selected_count": len(composition["selected"]),
        "added_dependencies": composition["added_dependencies"],
        "dependency_complete": composition["dependency_complete"],
        "missing_dependency_count": len(composition["missing_dependencies"]),
        "view_counts": {"tasks": len(tasks), "reviews": len(reviews), "resources": len(files)},
        "limitations": composition["limitations"],
        **paginate(rows, args),
    }
    if integration is not None:
        evidence = integration["evidence"]
        response.update(engine="godot", counts=integration["counts"],
                        evidence={"matches": evidence["matches"], "baseline": evidence["baseline"],
                                  "changed_file_count": len(evidence["changed_files"])},
                        integration_limits=integration["limitations"])
    return response


def design_call(root, name, args):
    if name == "studio_atlas":
        return search(read_catalog(root), args.get("kind", "all"), args.get("query", ""),
                      args.get("category"), args.get("genre"), args.get("limit", 10),
                      args.get("offset", 0))
    if name == "studio_reference":
        return reference(root, args)
    if name in ("studio_compose", "studio_integrate"):
        return proposal(root, name, args)
    raise ValueError("Unknown design tool")
