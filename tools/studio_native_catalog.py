"""Discover native picker metadata and intersect it with an explicit local policy.

Only the opt-in Codex CLI discovery command starts a native app-server.
No turn, thread, login, API key, model invocation or settings write is requested.
"""
import argparse
import hashlib
import json
from pathlib import Path
import queue
import re
import shutil
import subprocess
import threading
import time

from tools.studio_model_registry import HOSTS, select

MAX_BYTES = 512 * 1024
MAX_PAIRS = 256
MAX_AGE_SECONDS = 3600
IDENTIFIER = re.compile(r"[A-Za-z0-9_.:/-]{1,100}\Z")


def read_json(path):
    # Paths are supplied by the local operator, never by MCP tool arguments.
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        raise ValueError("Expected an operator-selected regular JSON file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Native catalog or policy exceeds size limit")
    return json.loads(raw.decode("utf-8"))


def validate_pair(row):
    if not isinstance(row, dict) or set(row) != {"model", "effort"}:
        raise ValueError("Expected native model and effort identifiers")
    if any(not isinstance(v, str) or not IDENTIFIER.fullmatch(v) for v in row.values()):
        raise ValueError("Invalid native model or effort identifier")
    return row["model"], row["effort"]


def snapshot(host, source, pairs, now=None):
    if host not in HOSTS or source not in ("codex-app-server", "operator-picker"):
        raise ValueError("Unknown host or discovery source")
    if source == "codex-app-server" and host != "codex":
        raise ValueError("Wrong host for Codex discovery")
    if not isinstance(pairs, list) or len(pairs) > MAX_PAIRS:
        raise ValueError("Native pair count exceeds limit")
    keys = sorted(set(validate_pair(row) for row in pairs))
    if not keys:
        raise ValueError("No discoverable model/effort combinations")
    return {"schema_version": 1, "host": host, "source": source,
            "observed_at": int(time.time() if now is None else now),
            "pairs": [{"model": m, "effort": e} for m, e in keys]}


def codex_pairs(models):
    rows = []
    if not isinstance(models, list):
        raise ValueError("Invalid model/list data")
    for model in models:
        if not isinstance(model, dict):
            raise ValueError("Invalid model/list entry")
        if model.get("hidden") is True:
            continue
        if model.get("hidden", False) is not False:
            raise ValueError("Invalid hidden flag")
        efforts = model.get("supportedReasoningEfforts", [])
        if not isinstance(efforts, list) or len(efforts) > 32:
            raise ValueError("Invalid supported efforts")
        for effort in efforts:
            if not isinstance(effort, dict):
                raise ValueError("Invalid effort entry")
            row = {"model": model["model"], "effort": effort["reasoningEffort"]}
            validate_pair(row)
            rows.append(row)
            if len(rows) > MAX_PAIRS:
                raise ValueError("Native pair count exceeds limit")
    return rows


def discover_codex():
    executable = shutil.which("codex")
    if executable is None:
        raise ValueError("Codex executable not found; use the native picker import")
    # Explicit local command only; use the native client's configured provider/auth.
    # No shell, additional provider, remote listener, or inference request.
    proc = subprocess.Popen([executable, "app-server"], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    inbox = queue.Queue(maxsize=32)
    deadline = time.monotonic() + 30

    def read_lines():
        try:
            for _ in range(256):
                line = proc.stdout.readline(MAX_BYTES + 1)
                if not line or len(line) > MAX_BYTES:
                    break
                inbox.put(line, timeout=1)
        except (OSError, queue.Full):
            pass
        finally:
            try:
                inbox.put(None, timeout=1)
            except queue.Full:
                pass

    reader = threading.Thread(target=read_lines, daemon=True)
    reader.start()

    def send(method, params, identifier=None):
        request = {"method": method, "params": params}
        if identifier is not None:
            request["id"] = identifier
        proc.stdin.write(json.dumps(request).encode("utf-8") + b"\n")
        proc.stdin.flush()

    def receive(identifier):
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ValueError("Native discovery timed out")
            try:
                line = inbox.get(timeout=remaining)
            except queue.Empty:
                raise ValueError("Native discovery timed out") from None
            if line is None:
                raise ValueError("Incomplete app-server response")
            message = json.loads(line.decode("utf-8"))
            if not isinstance(message, dict):
                raise ValueError("Unexpected app-server message")
            if "method" in message and "id" in message:
                raise ValueError("Discovery requires unsupported server interaction")
            if "id" not in message and "method" in message:
                continue
            if message.get("id") != identifier or "error" in message or "result" not in message:
                raise ValueError("Native discovery request refused")
            if not isinstance(message["result"], dict):
                raise ValueError("Invalid app-server result")
            return message["result"]

    try:
        send("initialize", {"clientInfo": {"name": "game-studio-pro-max",
                                          "title": "Game Studio Pro Max",
                                          "version": "0.1.0"}}, 0)
        receive(0)
        send("initialized", {})
        rows, seen, cursor = [], set(), None
        for identifier in range(1, 17):
            params = {"limit": 20, "includeHidden": False}
            if cursor is not None:
                params["cursor"] = cursor
            send("model/list", params, identifier)
            result = receive(identifier)
            rows.extend(codex_pairs(result["data"]))
            if len(rows) > MAX_PAIRS:
                raise ValueError("Native pair count exceeds limit")
            cursor = result.get("nextCursor")
            if cursor is None:
                return snapshot("codex", "codex-app-server", rows)
            if not isinstance(cursor, str) or not 1 <= len(cursor) <= 1024 or cursor in seen:
                raise ValueError("Invalid or repeated model cursor")
            seen.add(cursor)
        raise ValueError("Incomplete native catalog: page limit exceeded")
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait(timeout=5)
        proc.stdin.close()
        reader.join(timeout=1)
        if not reader.is_alive():
            proc.stdout.close()


def catalog_keys(catalog, host, now=None):
    if not isinstance(catalog, dict) or set(catalog) != {
            "schema_version", "host", "source", "observed_at", "pairs"}:
        raise ValueError("Invalid native snapshot")
    if type(catalog["schema_version"]) is not int or catalog["schema_version"] != 1 or catalog["host"] != host:
        raise ValueError("Native snapshot host/schema mismatch")
    observed = catalog["observed_at"]
    current = int(time.time() if now is None else now)
    if type(observed) is not int or not 0 <= current - observed <= MAX_AGE_SECONDS:
        raise ValueError("Native snapshot expired or has an invalid timestamp")
    normalized = snapshot(host, catalog["source"], catalog["pairs"], observed)
    if normalized != catalog:
        raise ValueError("Noncanonical native snapshot")
    return {(row["model"], row["effort"]) for row in normalized["pairs"]}


def resolve(profile, catalog, policy, now=None):
    if profile["profile"] == "T0" or profile["action"] == "stop-and-escalate":
        return profile
    def blocked(reason):
        return dict(profile, model=None, action="stop-and-request-capability",
                    approval_required=True, model_selection=reason)
    try:
        keys = catalog_keys(catalog, profile["host"], now)
    except ValueError:
        return blocked("refresh-native-catalog")
    # The policy is deliberately distinct from discovery: visibility says nothing
    # about the account's quota, billing, task competence or permitted use.
    if not isinstance(policy, dict) or set(policy) != {"host", "pairs"} or policy["host"] != profile["host"]:
        raise ValueError("Native policy host mismatch")
    if not isinstance(policy["pairs"], list) or not 1 <= len(policy["pairs"]) <= 64:
        raise ValueError("Expected 1–64 local policy pairs")
    # Validate the entire policy before filtering. Unknown/unranked pairs cannot
    # participate, even if exposed by the native picker.
    select(profile, json.dumps(policy, separators=(",", ":")))
    allowed = [r for r in policy["pairs"] if (r["model"], r["effort"]) in keys]
    if not allowed:
        return blocked("no-observed-policy-pair")
    result = select(profile, json.dumps({"host": profile["host"], "pairs": allowed},
                                       separators=(",", ":")))
    digest = hashlib.sha256(json.dumps(catalog, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    result.update(catalog_source=catalog["source"], catalog_observed_at=catalog["observed_at"],
                  catalog_sha256=digest, catalog_pair_count=len(keys),
                  locally_ranked_pair_count=len(allowed),
                  limitations="Observed picker metadata may be cached or from another signed-in session. Policy ranks and included usage are operator assertions. Confirm the active account, quota, exact pair and effective native settings before delegation.")
    if result["model"] is not None:
        result["model_selection"] = "observed-native-pair-with-local-policy"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("discover-codex", help="Explicit metadata-only Codex app-server query")
    imp = sub.add_parser("import-picker", help="Normalize operator-observed picker metadata")
    imp.add_argument("--host", choices=HOSTS, required=True)
    imp.add_argument("--input", type=Path, required=True, help="JSON list of {model, effort} objects")
    args = parser.parse_args()
    try:
        data = discover_codex() if args.command == "discover-codex" else snapshot(
            args.host, "operator-picker", read_json(args.input))
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        parser.exit(2, "Native discovery failed; check the installed client, active account and picker metadata.\n")
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
