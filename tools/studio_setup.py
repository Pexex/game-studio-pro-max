"""Project-local setup, managed updates and offline diagnostics.

Explicit apply only. No client launch, global config, package installation or inference.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

from tools.studio_budget import state, validate_policy
from tools.studio_checkpoint import digest
from tools.studio_install import ROOT, definitions, detect, safe_path, slug
from tools.studio_model_registry import select
from tools.studio_native_catalog import catalog_keys, read_json
from tools.studio_tasks import task_path

MANIFEST = ".studio-install.json"
MAX_FILE = 524288
MAX_FILES = 300
HOSTS = ("codex", "claude", "antigravity", "both", "all")
PROFILES = ("pilot", "all", "custom")
MANAGED = re.compile(r"STUDIO_START\.md|\.codex/agents/gspm-[a-z0-9-]+\.toml|"
                     r"\.(?:claude|agents)/agents/gspm-[a-z0-9-]+\.md|"
                     r"\.(?:claude|agents)/skills/[a-z0-9-]+/SKILL\.md")
HEX = re.compile(r"[0-9a-f]{64}")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_bytes(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError("Expected regular file: " + path.name)
    with path.open("rb") as stream:
        raw = stream.read(MAX_FILE + 1)
    if len(raw) > MAX_FILE:
        raise ValueError("File exceeds setup size limit: " + path.name)
    return raw


def current(path):
    if path.exists():
        return sha(read_bytes(path))
    if any(p.exists() and not p.is_dir() for p in path.parents):
        raise ValueError("File blocks destination directory")
    return None


def roots(target, vault, project, root, *, allow_nested_vault=False):
    supplied_vault = Path(vault).absolute()
    target, vault, root = (Path(p).resolve(strict=True) for p in (target, vault, root))
    if not all(p.is_dir() for p in (target, vault, root)):
        raise ValueError("Target, private vault and framework must be existing directories")
    # The framework must remain disjoint; never allow the vault to contain
    # the game or to be the game root itself.
    if any(a.is_relative_to(b) or b.is_relative_to(a)
           for a, b in ((target, root), (vault, root))) or target.is_relative_to(vault):
        raise ValueError("Framework must be separate; vault cannot equal or contain the game")
    if vault.is_relative_to(target):
        if not allow_nested_vault:
            raise ValueError("Vault is inside the game; explicitly use --allow-nested-vault after reviewing privacy")
        # Do not allow aliases or overlap with managed definitions or VCS metadata.
        # Refuse junctions/reparse points on Windows as well as ordinary symlinks.
        if supplied_vault != vault:
            raise ValueError("Use the real nested vault path, without links or aliases")
        relative = vault.relative_to(target)
        reserved = {".git", ".hg", ".svn", ".codex", ".claude", ".agents",
                    ".studio-install.json", "studio_start.md"}
        if any(part.casefold() in reserved for part in relative.parts):
            raise ValueError("Nested vault overlaps reserved game metadata")
        cursor = target
        for part in relative.parts:
            cursor = cursor / part
            attrs = getattr(cursor.lstat(), "st_file_attributes", 0)
            if cursor.is_symlink() or attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400):
                raise ValueError("Nested vault path must not use symlinks or reparse points")
    elif allow_nested_vault:
        raise ValueError("--allow-nested-vault requires an existing vault strictly inside the game")
    project_root = task_path(vault, project, "TASK-" + "0"*32).parent.parent
    if any(p.exists() and not p.is_dir() for p in (project_root, project_root.parent)):
        raise ValueError("Project vault directory is blocked")
    return target, vault, project_root, root


def selection(host, profile="pilot", roles=(), skills=(), enable_write=False):
    if host not in HOSTS or profile not in PROFILES or type(enable_write) is not bool:
        raise ValueError("Invalid setup selection")
    if not isinstance(roles, (list, tuple)) or not isinstance(skills, (list, tuple)) or max(len(roles), len(skills)) > 100:
        raise ValueError("Too many selected roles or skills")
    return {"host": host, "profile": profile, "roles": sorted(set(map(slug, roles))),
            "skills": sorted(set(map(slug, skills))), "enable_write": enable_write}


def manifest(target, project):
    path = safe_path(target, MANIFEST)
    if not path.exists():
        return None
    value = json.loads(read_bytes(path).decode("utf-8"))
    if (not isinstance(value, dict) or set(value) != {"schema_version", "project", "selection", "owned"}
            or type(value["schema_version"]) is not int or value["schema_version"] != 1
            or value["project"] != project or not isinstance(value["selection"], dict)
            or selection(**value["selection"]) != value["selection"]
            or not isinstance(value["owned"], dict) or len(value["owned"]) > MAX_FILES
            or any(not MANAGED.fullmatch(p) or not isinstance(h, str) or not HEX.fullmatch(h)
                   for p, h in value["owned"].items())):
        raise ValueError("Invalid setup manifest or project mismatch")
    return value


def desired(config, root):
    output = definitions(config["host"], config["profile"], config["roles"], config["skills"],
                         config["enable_write"], root=root)
    if len(output) > MAX_FILES or any(not MANAGED.fullmatch(p) or len(s.encode("utf-8")) > MAX_FILE
                                      for p, s in output.items()):
        raise ValueError("Unsupported generated path or size")
    return {p: s.encode("utf-8") for p, s in output.items()}


def inspect_files(target, output, owned):
    rows = []
    for relative, raw in sorted(output.items()):
        old = current(safe_path(target, relative))
        new = sha(raw)
        if old is None:
            status = "restore" if relative in owned else "new"
        elif old == new:
            status = "unchanged" if relative in owned else "existing-identical-unmanaged"
        elif owned.get(relative) == old:
            status = "update"
        else:
            status = "conflict"
        rows.append({"path": relative, "status": status, "before": old, "after": new})
    for relative in sorted(owned.keys() - output.keys()):
        old = current(safe_path(target, relative))
        rows.append({"path": relative, "status": "retired-retained", "before": old, "after": old})
    return rows


def write_checked(path, raw, expected):
    # Per-file atomic replacement for previously managed files. No multi-file
    # transaction or protection against another concurrent local writer.
    if current(path) != expected:
        raise ValueError("Destination changed after preview: " + path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    if expected is None:
        with path.open("xb") as stream:
            stream.write(raw)
        return
    fd, name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if current(path) != expected:
            raise ValueError("Destination changed during update: " + path.name)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def setup(target, vault, project, *, config=None, update=False, apply=False,
          budget_policy=None, confirm_sha256=None, root=ROOT, allow_nested_vault=False):
    target, vault, project_root, root = roots(target, vault, project, root, allow_nested_vault=allow_nested_vault)
    previous = manifest(target, project)
    manifest_path = safe_path(target, MANIFEST)
    before_manifest = current(manifest_path)
    if update:
        if previous is None or config is not None:
            raise ValueError("Update requires existing manifest; selection is preserved")
        config = previous["selection"]
    else:
        if config is None or selection(**config) != config:
            raise ValueError("Explicit setup selection required")
        if previous is not None and config != previous["selection"]:
            raise ValueError("Selection differs; use existing selection or reconcile manually")
    owned = dict(previous["owned"]) if previous else {}
    output = desired(config, root)
    if len(set(owned) | set(output)) > MAX_FILES:
        raise ValueError("Managed file history exceeds limit; reconcile retired files manually")
    rows = inspect_files(target, output, owned)
    # Setup creates only a missing state note. Never overwrite a user's note.
    note = safe_path(vault, "03-Projects/" + project + "/State.md")
    note_before = current(note)
    note_raw = read_bytes(safe_path(root, "vault/08-Templates/Project-State.md"))
    policy_path = safe_path(vault, "03-Projects/" + project + "/.studio-budget/policy.json")
    policy_before = current(policy_path)
    existing_policy, attempts = None, []
    if project_root.is_dir():
        existing_policy, attempts = state(vault, project)
    active = sum(r["status"] == "reserved" for r in attempts)
    policy_raw = None
    if budget_policy is not None:
        validate_policy(budget_policy)
        if existing_policy is not None and existing_policy != budget_policy:
            raise ValueError("Existing budget differs; setup never changes allowances")
        if policy_before is None:
            policy_raw = (json.dumps(budget_policy, indent=2) + "\n").encode("utf-8")
    conflicts = [r["path"] for r in rows if r["status"] == "conflict"]
    result = {"status": "blocked" if conflicts or active else "preview", "selection": config,
              "project": project, "files": rows, "conflicts": conflicts,
              "vault_layout": "nested" if allow_nested_vault else "external",
              "vault_privacy": "Unverified; review Git tracking, remote and sync settings before applying" if allow_nested_vault else "Unverified",
              "outstanding_reservations": active,
              "state_note": "preserve" if note_before is not None else "create",
              "budget": "configured" if existing_policy is not None else
                        "create" if policy_raw is not None else "unconfigured",
              "applied": False, "authorization": "none",
              "limitations": "Single operator; no multi-file transaction. No global settings, native launch or automatic deletion."}
    # Bind an optional operator confirmation to the exact preview, including
    # destinations, generated bytes, existing state and budget policy.
    result["preview_sha256"] = digest({
        "target": str(target), "vault": str(vault), "framework": str(root),
        "project": project, "selection": config, "update": update,
        "allow_nested_vault": allow_nested_vault,
        "manifest_before": before_manifest, "files": rows,
        "state_before": note_before, "state_template": sha(note_raw),
        "budget_before": policy_before,
        "budget_requested": budget_policy, "outstanding_reservations": active,
    })
    if confirm_sha256 is not None and (not apply or confirm_sha256 != result["preview_sha256"]):
        raise ValueError("Setup preview changed or confirmation not applicable; preview again")
    if not apply:
        return result
    if conflicts or active:
        raise ValueError("Conflicting files or outstanding reservations; no setup changes applied")
    if current(manifest_path) != before_manifest:
        raise ValueError("Manifest changed after preview")
    for row in rows:
        relative = row["path"]
        if row["status"] in ("new", "restore", "update"):
            write_checked(safe_path(target, relative), output[relative], row["before"])
            owned[relative] = row["after"]
        elif row["status"] == "unchanged":
            owned[relative] = row["after"]
        # Identical unmanaged files are deliberately not adopted.
    if note_before is None:
        write_checked(safe_path(vault, "03-Projects/" + project + "/State.md"), note_raw, None)
    if policy_raw is not None:
        write_checked(safe_path(vault, "03-Projects/" + project + "/.studio-budget/policy.json"), policy_raw, None)
    value = {"schema_version": 1, "project": project, "selection": config, "owned": owned}
    raw = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    if sha(raw) != before_manifest:
        write_checked(safe_path(target, MANIFEST), raw, before_manifest)
    result.update(status="applied", applied=True)
    return result


def doctor(target, vault, project, *, catalog=None, policy=None, root=ROOT, allow_nested_vault=False):
    target, vault, project_root, root = roots(target, vault, project, root, allow_nested_vault=allow_nested_vault)
    checks = []
    def add(name, status, detail):
        checks.append({"check": name, "status": status, "detail": detail})
    add("python", "ok" if sys.version_info >= (3, 10) else "blocked", "Python 3.10+ required")
    add("git", "ok" if shutil.which("git") else "optional", "Git recommended for version control")
    add("obsidian", "optional", "Open the private vault in Obsidian if desired; not required")
    add("vault-layout", "unverified" if allow_nested_vault else "ok",
        "Nested vault explicitly selected; Git tracking, remote and sync privacy unverified" if allow_nested_vault else
        "External vault; privacy is not verified")
    previous = None
    try:
        previous = manifest(target, project)
        if previous is None:
            add("installation", "action", "Run setup install")
        else:
            rows = inspect_files(target, desired(previous["selection"], root), previous["owned"])
            counts = {s: sum(r["status"] == s for r in rows) for s in sorted({r["status"] for r in rows})}
            add("installation", "blocked" if counts.get("conflict") else
                "action" if any(counts.get(s) for s in ("new", "restore", "update", "retired-retained")) else "ok",
                counts)
    except (OSError, ValueError, TypeError, KeyError):
        add("installation", "blocked", "Invalid manifest, generated files or destination; inspect locally")
    hosts = detect()
    chosen = previous["selection"]["host"] if previous else None
    selected = ("codex", "claude", "antigravity") if chosen == "all" else (
        ("codex", "claude") if chosen == "both" else (chosen,) if chosen else tuple(hosts))
    for host in selected:
        add("client:" + host, "unverified" if hosts[host]["executable"] else "action",
            "Executable detected; native support unverified" if hosts[host]["executable"] else
            "Not on PATH; GUI/manual client may still be available")
    try:
        note = safe_path(vault, "03-Projects/" + project + "/State.md")
        add("project-state", "ok" if current(note) is not None else "action", "Private project State.md")
        budget, rows = state(vault, project) if project_root.is_dir() else (None, [])
        add("budget", "ok" if budget is not None else "action",
            "Local policy and ledger readable" if budget is not None else "Configure explicit allowances before runtime reservation")
        if budget is not None and any(r["status"] == "reserved" for r in rows):
            add("reservations", "action", "Outstanding reservations; reconcile before changing native sessions")
    except (OSError, ValueError, TypeError, KeyError):
        add("vault-state", "blocked", "Invalid state note or budget data; restore or reconcile locally")
    if catalog is None and policy is None:
        add("native-policy", "action", "Supply observed catalog and operator-approved policy; no defaults inferred")
    else:
        try:
            host = catalog["host"]
            if host not in selected:
                raise ValueError("Host not selected")
            keys = catalog_keys(catalog, host)
            profile = {"host": host, "profile": "T1", "action": "propose-native-delegation", "model": None}
            select(profile, json.dumps(policy, separators=(",", ":")))
            allowed = [r for r in policy["pairs"] if (r["model"], r["effort"]) in keys
                       and r["available"] and r["authorized"] and r["included"]]
            add("native-policy", "unverified" if allowed else "blocked",
                "Observed and locally allowed pairs exist; active account and task suitability unverified" if allowed else
                "No observed and locally allowed pair")
        except (OSError, ValueError, TypeError, KeyError):
            add("native-policy", "blocked", "Invalid, expired or mismatched native metadata/policy")
    return {"status": "blocked" if any(c["status"] == "blocked" for c in checks) else
            "needs-operator-action" if any(c["status"] == "action" for c in checks) else "local-checks-passed",
            "checks": checks, "native_execution_verified": False, "authorization": "none"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("install", "update", "doctor"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--target", required=True)
        cmd.add_argument("--vault", required=True)
        cmd.add_argument("--project", required=True)
        cmd.add_argument("--allow-nested-vault", action="store_true",
                         help="Explicitly reuse an existing vault inside the game; review Git/sync privacy first")
        if name != "doctor":
            cmd.add_argument("--apply", action="store_true")
            cmd.add_argument("--confirm-sha256", help="Require exact previously reviewed preview digest")
            cmd.add_argument("--budget-policy", type=Path)
        else:
            cmd.add_argument("--catalog", type=Path)
            cmd.add_argument("--policy", type=Path)
        if name == "install":
            cmd.add_argument("--host", choices=HOSTS, required=True)
            cmd.add_argument("--profile", choices=PROFILES, default="pilot")
            cmd.add_argument("--role", action="append", default=[])
            cmd.add_argument("--skill", action="append", default=[])
            cmd.add_argument("--enable-write", action="store_true")
    a = p.parse_args()
    try:
        if a.command == "doctor":
            result = doctor(a.target, a.vault, a.project, catalog=read_json(a.catalog) if a.catalog else None,
                            policy=read_json(a.policy) if a.policy else None,
                            allow_nested_vault=a.allow_nested_vault)
        else:
            config = selection(a.host, a.profile, a.role, a.skill, a.enable_write) if a.command == "install" else None
            result = setup(a.target, a.vault, a.project, config=config, update=a.command == "update",
                           apply=a.apply, budget_policy=read_json(a.budget_policy) if a.budget_policy else None,
                           confirm_sha256=a.confirm_sha256, allow_nested_vault=a.allow_nested_vault)
    except (OSError, ValueError, TypeError, KeyError, UnicodeError) as exc:
        p.exit(2, "Setup refused: %s\n" % exc)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] == "blocked":
        p.exit(2)


if __name__ == "__main__":
    main()
