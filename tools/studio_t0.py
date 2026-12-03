"""Bounded T0 controller operations. No inference, shell or project writes."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

from tools.studio_budget import report
from tools.studio_checkpoint import digest
from tools.studio_dispatch import inspect_result
from tools.studio_host_bridge import specialist_brief
from tools.studio_native_catalog import read_json
from tools.studio_runtime import check_bundle, wave_summary
from tools.studio_tasks import task_path, read, blockers
from tools.studio_telemetry import analyze, read_export, object_without_duplicates

MAX_BYTES = 1024 * 1024
MAX_TEXT = 65536
MAX_OUTPUT = 32768
OPERATIONS = ("budget-summary", "task-summary", "wave-summary", "brief-summary",
              "result-summary", "telemetry-summary", "verify-files")


def local_bytes(path, limit):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("Expected an explicitly selected regular file")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Selected file exceeds byte limit")
    return raw


def load_object(path):
    return json.loads(local_bytes(path, MAX_BYTES).decode("utf-8"),
                      object_pairs_hook=object_without_duplicates)


def project_file(root, relative):
    # Relative, literal file names only: no wildcard, traversal or Windows ADS.
    if (not isinstance(relative, str) or not 1 <= len(relative) <= 512
            or "\\" in relative or ":" in relative or any(ord(c) < 32 for c in relative)
            or any(part in ("", ".", "..") or part.startswith(".")
                   or part.endswith((".", " ")) for part in relative.split("/"))):
        raise ValueError("Invalid relative project path")
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Expected approved directory")
    path = root
    for part in relative.split("/"):
        path = path / part
        if path.is_symlink() or getattr(path.lstat(), "st_file_attributes", 0) & 0x400:
            raise ValueError("Symlink or reparse point refused")
    if not path.resolve(strict=True).is_relative_to(root) or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("Expected regular file inside approved root")
    return path


def verify_files(root, manifest):
    if not isinstance(manifest, list) or not 1 <= len(manifest) <= 64:
        raise ValueError("Expected 1..64 explicit file records")
    seen, result = set(), []
    for item in manifest:
        if (not isinstance(item, dict) or set(item) != {"path", "sha256"}
                or not isinstance(item["path"], str)
                or item["path"].casefold() in seen
                or not isinstance(item["sha256"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])):
            raise ValueError("Invalid or duplicate manifest record")
        seen.add(item["path"].casefold())
        path = project_file(root, item["path"])
        raw = local_bytes(path, MAX_BYTES)
        actual = hashlib.sha256(raw).hexdigest()
        result.append({"path": item["path"], "matches": actual == item["sha256"],
                       "sha256": actual, "bytes": len(raw)})
    return {"all_match": all(r["matches"] for r in result), "files": result}


def task_summary(vault, project, task_id):
    path = task_path(vault, project, task_id)
    local_bytes(path, MAX_TEXT)
    record = read(path)
    return {"task_id": record["id"], "status": record["status"],
            "owner": record["plan"]["owner"], "reviewer": record["plan"]["reviewer"],
            "blockers": blockers(vault, project, record), "task_sha256": digest(record)}


def summarize_wave(bundle, project):
    body = check_bundle(bundle, project)
    if not isinstance(body["packets"], list) or not 1 <= len(body["packets"]) <= 4:
        raise ValueError("Invalid packet count")
    for p in body["packets"]:
        c = p["contract"]
        if (p["dispatch_id"] != "DSP-" + digest(c) or c["project"] != project
                or c["context_sha256"] != digest(p["context"])):
            raise ValueError("Inconsistent wave packet")
    result = wave_summary(bundle)
    # A summary is not a handoff and cannot authorize a reservation.
    return result


def execute(operation, *, vault=None, project=None, task_id=None, path=None,
            packet_path=None, dispatch_id=None, catalog_path=None, policy_path=None,
            root=None):
    if operation not in OPERATIONS:
        raise ValueError("Unknown deterministic operation")
    if operation != "verify-files" and operation != "telemetry-summary":
        if vault is None or project is None:
            raise ValueError("Explicit vault and project required")
    if operation == "budget-summary":
        current = report(vault, project)
        result = {k: current[k] for k in ("enabled", "policy", "policy_governance", "totals")}
    elif operation == "task-summary":
        result = task_summary(vault, project, task_id)
    elif operation == "wave-summary":
        result = summarize_wave(load_object(path), project)
    elif operation == "brief-summary":
        brief = specialist_brief(vault, project, load_object(path), dispatch_id,
                                 catalog=read_json(catalog_path), policy=read_json(policy_path))
        result = {"dispatch_id": dispatch_id, "characters": len(brief),
                  "utf8_bytes": len(brief.encode("utf-8")),
                  "sha256": hashlib.sha256(brief.encode("utf-8")).hexdigest()}
    elif operation == "result-summary":
        result = inspect_result(vault, project, task_id, load_object(packet_path), load_object(path))
        # Existing inspector verifies structure and claimed observations, not actual evidence.
    elif operation == "telemetry-summary":
        data, sha = read_export(path)
        obs = analyze(data, sha)
        result = {k: obs[k] for k in ("status", "dispatch_id", "source_sha256",
                                     "observed_usage", "usage_candidate", "coverage")}
    else:
        result = verify_files(root, load_object(path))
    output = {"profile": "T0", "operation": operation, "result": result,
              "authorization": "none", "inference_invoked": False,
              "limitations": "Read-only local operation. No task acceptance, host permission or measured host token saving implied."}
    if len(json.dumps(output, ensure_ascii=False).encode("utf-8")) > MAX_OUTPUT:
        raise ValueError("Result exceeds compact output budget; narrow the selection")
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="operation", required=True)
    for name in OPERATIONS:
        cmd = sub.add_parser(name)
        if name not in ("verify-files", "telemetry-summary"):
            cmd.add_argument("--vault", required=True)
            cmd.add_argument("--project", required=True)
        if name in ("task-summary", "result-summary"):
            cmd.add_argument("--task-id", required=True)
        if name not in ("task-summary", "budget-summary"):
            cmd.add_argument("--input", dest="path", type=Path, required=True)
        if name == "brief-summary":
            cmd.add_argument("--dispatch-id", required=True)
            cmd.add_argument("--catalog", dest="catalog_path", type=Path, required=True)
            cmd.add_argument("--policy", dest="policy_path", type=Path, required=True)
        if name == "result-summary":
            cmd.add_argument("--packet", dest="packet_path", type=Path, required=True)
        if name == "verify-files":
            cmd.add_argument("--root", required=True, type=Path)
    args = vars(p.parse_args())
    try:
        result = execute(**args)
    except (OSError, ValueError, KeyError, TypeError, UnicodeError, RecursionError, AttributeError):
        p.exit(2, "T0 operation refused: invalid, unsupported or inconsistent selected input\n")
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
