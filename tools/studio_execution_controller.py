"""Single-turn Codex event controller; caller owns the authorized transport.

No client launch, socket connection, autonomous timer, inference or ledger write.
Replay is synthetic/offline. A stop request is not proof of termination.
"""
import argparse
import copy
import json

from tools.studio_checkpoint import digest
from tools.studio_execution_monitor import plan as monitor_plan, Monitor
from tools.studio_telemetry import normalize, analyze, read_export, IDENT, MAX_EVENTS, MAX_BYTES


def binding(vault, project, request):
    if (not isinstance(request, dict) or set(request) != {
            "schema_version", "dispatch_id", "thread_id", "client_version", "mode",
            "baseline", "limits", "silence_seconds", "scope_confirmed"}
            or type(request["schema_version"]) is not int or request["schema_version"] != 1
            or request["mode"] not in ("dedicated", "direct", "virtual-specialist")
            or request["scope_confirmed"] is not True
            or not isinstance(request["client_version"], str) or not IDENT.fullmatch(request["client_version"])
            or type(request["silence_seconds"]) is not int
            or not 1 <= request["silence_seconds"] <= 300):
        raise ValueError("Invalid pre-execution binding")
    normalize(request["baseline"])
    monitor = monitor_plan(vault, project, request["dispatch_id"], request["thread_id"], request["limits"])
    if request["silence_seconds"] > request["limits"]["max_seconds"]:
        raise ValueError("Silence threshold exceeds execution time limit")
    body = {"schema_version": 1, "request": copy.deepcopy(request), "monitor": monitor}
    return {"binding": body, "binding_sha256": digest(body), "authorization": "none",
            "limitations": "Reviewed reservation-bound baseline; actual thread identity, scope and native settings need external verification."}


class Controller:
    def __init__(self, envelope, approved_sha256):
        if (not isinstance(envelope, dict) or envelope.get("authorization") != "none"
                or digest(envelope["binding"]) != envelope["binding_sha256"]
                or approved_sha256 != envelope["binding_sha256"]):
            raise ValueError("Exact approved binding required")
        self.envelope = copy.deepcopy(envelope)
        body = self.envelope["binding"]
        self.request = body["request"]
        self.monitor = Monitor(body["monitor"], body["monitor"]["plan_sha256"])
        self.thread = self.request["thread_id"]
        self.turn = None
        self.elapsed = 0
        self.last_advance = 0
        self.advances = 0
        self.events = []
        self.event_bytes = 0
        self.reasons = []
        self.integrity_failed = False
        self.interrupt = None
        self.ack = None
        self.terminal = None
        self.closed = False

    def reason(self, name, *, integrity=False):
        if name not in self.reasons:
            self.reasons.append(name)
        self.integrity_failed |= integrity

    def clock(self, elapsed):
        if type(elapsed) is not int or not self.elapsed <= elapsed <= 86400:
            self.reason("invalid-clock", integrity=True)
        else:
            self.elapsed = elapsed
        if self.terminal is None:
            if self.elapsed >= self.request["limits"]["max_seconds"]:
                self.reason("elapsed-limit-reached")
            if self.elapsed - self.last_advance >= self.request["silence_seconds"]:
                self.reason("telemetry-silence")

    def attach_turn(self, turn_id):
        """Call only with the turn returned by the approved native start."""
        if self.turn is not None or self.closed or self.reasons or not isinstance(turn_id, str) or not IDENT.fullmatch(turn_id):
            raise ValueError("Cannot bind an unverified, second or stopped turn")
        self.turn = turn_id

    def export(self, stopped=False):
        return {"schema_version": 1, "host": "codex", "dispatch_id": self.request["dispatch_id"],
                "thread_id": self.thread, "client_version": self.request["client_version"],
                "baseline": self.request["baseline"], "session_stopped": stopped,
                "scope_confirmed": self.request["scope_confirmed"], "events": copy.deepcopy(self.events)}

    def tick(self, elapsed):
        if self.closed:
            raise ValueError("Controller closed")
        self.clock(elapsed)
        return self.status()

    def feed(self, message, elapsed):
        """Accept selected v2 usage/terminal notifications from the owning adapter.

        A foreign event delivered to this scoped controller is an integrity failure.
        The adapter must route unrelated events and server requests elsewhere.
        """
        if self.closed or self.turn is None:
            raise ValueError("No open bound turn")
        self.clock(elapsed)
        try:
            method, p = message["method"], message["params"]
            if p["threadId"] != self.thread:
                raise ValueError("Wrong thread")
            if method == "thread/tokenUsage/updated":
                if p["turnId"] != self.turn or len(self.events) >= MAX_EVENTS:
                    raise ValueError("Wrong turn or event capacity")
                size = len(json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
                if self.event_bytes + size > MAX_BYTES // 2:
                    raise ValueError("Event export capacity")
                self.events.append(copy.deepcopy(message))
                self.event_bytes += size
                data = self.export()
                result = self.monitor.observe(data, digest(data), self.elapsed)
                # A reused session is never declared stopped by a usage notification.
                for reason in result["reasons"]:
                    self.reason(reason, integrity=reason in (
                        "invalid-or-mismatched-telemetry", "telemetry-gap", "invalid-or-regressing-clock"))
                advances = result["positive_advances"] or 0
                if advances > self.advances:
                    self.last_advance = self.elapsed
                    self.advances = advances
            elif method == "turn/completed":
                turn = p["turn"]
                if turn["id"] != self.turn or turn["status"] not in ("completed", "failed", "interrupted"):
                    raise ValueError("Wrong or nonterminal turn")
                if self.terminal is not None and self.terminal != turn["status"]:
                    raise ValueError("Conflicting terminal status")
                self.terminal = turn["status"]
            else:
                raise ValueError("Unsupported scoped event")
        except (ValueError, KeyError, TypeError, AttributeError, UnicodeError, RecursionError):
            self.reason("invalid-or-foreign-event", integrity=True)
        return self.status()

    def next_interrupt(self, request_id):
        """Return one request for the caller to transmit; never transmit here."""
        if (not self.reasons or self.turn is None or self.terminal is not None
                or self.interrupt is not None or self.closed):
            return None
        if not isinstance(request_id, str) or not IDENT.fullmatch(request_id):
            raise ValueError("Require a unique caller-owned request ID")
        self.interrupt = request_id
        return {"id": request_id, "method": "turn/interrupt",
                "params": {"threadId": self.thread, "turnId": self.turn}}

    def receive_interrupt_response(self, response):
        if self.closed or self.interrupt is None or self.ack is not None:
            raise ValueError("No outstanding interrupt response")
        if (not isinstance(response, dict) or response.get("id") != self.interrupt
                or ("result" in response) == ("error" in response)):
            self.reason("interrupt-response-mismatch", integrity=True)
            return self.status()
        self.ack = "acknowledged" if response.get("result") == {} and "error" not in response else "failed"
        if self.ack == "failed":
            self.reason("interrupt-refused")
        return self.status()

    def status(self):
        return {"status": ("closed-evidence" if self.closed else "terminal-awaiting-final-evidence"
                           if self.terminal else "stop-required" if self.reasons else
                           "active" if self.turn else "awaiting-turn"),
                "elapsed_seconds": self.elapsed, "observed_total_tokens": self.monitor.usage,
                "positive_advances": self.advances, "reasons": list(self.reasons),
                "integrity_failed": self.integrity_failed, "interrupt_prepared": self.interrupt is not None,
                "interrupt_response": self.ack, "terminal_status": self.terminal,
                "authorization": "none", "ledger_changed": False}

    def finish(self, final_counts, *, final_scope_confirmed, no_active_work_confirmed,
               session_stopped_confirmed):
        """Require separate final-counter and quiescence evidence; never guess zero."""
        if self.closed or self.terminal is None or self.integrity_failed:
            raise ValueError("No trustworthy terminal evidence")
        if final_scope_confirmed is not True or no_active_work_confirmed is not True:
            raise ValueError("Final scope or quiescence unconfirmed")
        dedicated = self.request["mode"] == "dedicated"
        if session_stopped_confirmed is not dedicated:
            raise ValueError("Session stop confirmation must match the execution scope")
        data = self.export(stopped=dedicated)
        observed = analyze(data, digest(data))
        allowed = [] if dedicated else ["session-stop-unconfirmed"]
        if (observed["coverage"]["reasons"] != allowed
                or normalize(final_counts) != observed["final"]):
            raise ValueError("Incomplete or mismatched final counters")
        self.closed = True
        evidence = data if dedicated else {
            "schema_version": 1, "mode": self.request["mode"], "closed_turns_confirmed": True,
            "scope_disjoint_confirmed": True, "turn_ids": [self.turn], "telemetry": data}
        return {"controller": self.status(), "usage": observed["observed_usage"],
                "evidence": evidence, "evidence_sha256": digest(evidence),
                "outcome_candidate": "completed" if self.terminal == "completed" else
                                     "failed" if self.terminal == "failed" else "abandoned",
                "limitations": "Terminal transport message and final scope attestations require independent verification. "
                               "No result acceptance or settlement; no hard token cap."}


def replay(envelope, approved_sha256, script):
    if (not isinstance(script, dict) or set(script) != {"turn_id", "steps", "final"}
            or not isinstance(script["steps"], list) or len(script["steps"]) > 2200):
        raise ValueError("Invalid bounded replay")
    c = Controller(envelope, approved_sha256)
    c.attach_turn(script["turn_id"])
    requests = []
    for step in script["steps"]:
        if not isinstance(step, dict):
            raise ValueError("Invalid replay step")
        kind = step["kind"]
        if kind == "event" and set(step) == {"kind", "message", "elapsed"}:
            c.feed(step["message"], step["elapsed"])
        elif kind == "tick" and set(step) == {"kind", "elapsed"}:
            c.tick(step["elapsed"])
        elif kind == "interrupt-response" and set(step) == {"kind", "response"}:
            c.receive_interrupt_response(step["response"])
        else:
            raise ValueError("Invalid replay step")
        request = c.next_interrupt("fixture-interrupt-1")
        if request is not None:
            requests.append(request)
    final = c.finish(**script["final"]) if script["final"] is not None else None
    return {"mode": "offline-replay", "status": c.status(), "prepared_requests": requests,
            "native_requests_sent": 0, "final": final, "authorization": "none"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("bind", "replay"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--vault", required=True)
        cmd.add_argument("--project", required=True)
        cmd.add_argument("--request", required=True)
        if name == "replay":
            cmd.add_argument("--confirm-sha256", required=True)
            cmd.add_argument("--script", required=True)
    a = p.parse_args()
    try:
        envelope = binding(a.vault, a.project, read_export(a.request)[0])
        out = envelope if a.command == "bind" else replay(
            envelope, a.confirm_sha256, read_export(a.script)[0])
    except (OSError, ValueError, KeyError, TypeError, AttributeError, UnicodeError, RecursionError):
        p.exit(2, "Controller refused: invalid binding or selected replay evidence\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
