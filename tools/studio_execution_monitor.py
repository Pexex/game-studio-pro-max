"""Native execution monitor decision core; no native process or transport control.

Controller supplies scoped telemetry, a monotonic elapsed clock and turn-stop
evidence. Stop is latched; a recommendation is not an interrupt or settlement.
"""
import argparse
import json

from tools.studio_budget import state
from tools.studio_checkpoint import digest
from tools.studio_telemetry import analyze, read_export, DISPATCH, IDENT, MAX_TOKENS

MAX_SECONDS = 86400
MAX_ADVANCES = 2000


def validate_limits(value, reservation):
    if not isinstance(value, dict) or set(value) != {"max_tokens", "max_seconds", "max_advances"}:
        raise ValueError("Expected explicit monitor limits")
    for key, upper in (("max_tokens", reservation), ("max_seconds", MAX_SECONDS),
                       ("max_advances", MAX_ADVANCES)):
        if type(value[key]) is not int or not 1 <= value[key] <= upper:
            raise ValueError("Invalid monitor limit: " + key)
    return dict(value)


def plan(vault, project, dispatch_id, thread_id, limits):
    if not isinstance(dispatch_id, str) or not DISPATCH.fullmatch(dispatch_id):
        raise ValueError("Invalid dispatch ID")
    if not isinstance(thread_id, str) or not IDENT.fullmatch(thread_id):
        raise ValueError("Invalid observed thread reference")
    policy, rows = state(vault, project)
    matches = [r for r in rows if r["dispatch_id"] == dispatch_id and r["status"] == "reserved"]
    if policy is None or len(matches) != 1:
        raise ValueError("One existing outstanding reservation required")
    row = matches[0]
    body = {"schema_version": 1, "project": project, "host": "codex",
            "dispatch_id": dispatch_id, "thread_id": thread_id,
            "reservation_sha256": digest(row), "budget_policy_sha256": digest(policy),
            "reservation_tokens": row["reserved_tokens"],
            "limits": validate_limits(limits, row["reserved_tokens"])}
    return {"plan": body, "plan_sha256": digest(body), "authorization": "none",
            "limitations": "Operator must verify actual thread binding, clock and permissions. No live monitor started."}


class Monitor:
    """Stateful decision core for one explicitly attributed native thread.

    The adapter must deliver complete cumulative exports and monotonic elapsed
    seconds (including ticks during silence). Never interpret positive advances
    as an exact request count. Native stop evidence remains operator-attested.
    """

    def __init__(self, envelope, approved_sha256):
        if (not isinstance(envelope, dict) or set(envelope) !=
                {"plan", "plan_sha256", "authorization", "limitations"}
                or envelope["authorization"] != "none"
                or digest(envelope["plan"]) != envelope["plan_sha256"]
                or approved_sha256 != envelope["plan_sha256"]):
            raise ValueError("Exact reviewed monitor plan required")
        self.plan = envelope["plan"]
        if (self.plan["schema_version"] != 1 or self.plan["host"] != "codex"
                or not DISPATCH.fullmatch(self.plan["dispatch_id"])
                or not IDENT.fullmatch(self.plan["thread_id"])):
            raise ValueError("Unsupported monitor plan")
        self.limits = validate_limits(self.plan["limits"], self.plan["reservation_tokens"])
        self.elapsed = 0
        self.usage = None
        self.advances = None
        self.baseline = None
        self.final = None
        self.reasons = []
        self.stopped = False
        self.last_report = None

    def _reason(self, reason):
        if reason not in self.reasons:
            self.reasons.append(reason)

    def _clock(self, elapsed):
        if type(elapsed) is not int or not self.elapsed <= elapsed <= MAX_SECONDS:
            self._reason("invalid-or-regressing-clock")
        else:
            self.elapsed = elapsed
        if self.elapsed >= self.limits["max_seconds"]:
            self._reason("elapsed-limit-reached")

    def _result(self):
        status = ("stopped-awaiting-settlement" if self.stopped else
                  "stop-required" if self.reasons else "continue-candidate")
        return {"status": status, "dispatch_id": self.plan["dispatch_id"],
                "thread_id": self.plan["thread_id"], "elapsed_seconds": self.elapsed,
                "observed_total_tokens": self.usage, "positive_advances": self.advances,
                "remaining_observed_tokens": (None if self.usage is None else
                                               self.limits["max_tokens"] - self.usage),
                "reasons": list(self.reasons), "stop_confirmed_by_operator": self.stopped,
                "native_interrupt_sent": False, "ledger_changed": False,
                "authorization": "none",
                "limitations": "Advisory stop decision only; in-flight generation may overshoot. Missing telemetry is not zero. No verified native termination, quota or billing."}

    def tick(self, elapsed):
        self._clock(elapsed)
        if self.usage is None:
            self._reason("usage-unavailable")
        return self._result()

    def observe(self, data, source_sha256, elapsed):
        self._clock(elapsed)
        if self.stopped:
            raise ValueError("Monitor already closed; retain final evidence separately")
        try:
            observed = analyze(data, source_sha256)
            if (observed["dispatch_id"] != self.plan["dispatch_id"]
                    or observed["thread_id"] != self.plan["thread_id"]
                    or not observed["coverage"]["scope_operator_confirmed"]):
                raise ValueError("Unconfirmed or mismatched telemetry scope")
            if (self.baseline is not None and observed["baseline"] != self.baseline
                    or self.final is not None and any(observed["final"][k] < self.final[k]
                                                     for k in self.final)
                    or self.advances is not None and
                    observed["coverage"]["positive_advances"] < self.advances):
                raise ValueError("Telemetry reset or regressing cumulative history")
            self.baseline, self.final = observed["baseline"], observed["final"]
            self.usage = observed["observed_usage"]["total_tokens"]
            self.advances = observed["coverage"]["positive_advances"]
            self.last_report = observed
            if observed["coverage"]["gap_advances"]:
                self._reason("telemetry-gap")
            if self.usage >= self.limits["max_tokens"]:
                self._reason("token-limit-reached")
            if self.advances >= self.limits["max_advances"]:
                self._reason("advance-limit-reached")
            if observed["coverage"]["stop_operator_confirmed"]:
                self.stopped = True
        except (ValueError, TypeError, KeyError, AttributeError):
            self._reason("invalid-or-mismatched-telemetry")
        return self._result()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("plan", "inspect"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--vault", required=True)
        cmd.add_argument("--project", required=True)
        cmd.add_argument("--dispatch-id", required=True)
        cmd.add_argument("--thread-id", required=True)
        cmd.add_argument("--max-tokens", required=True, type=int)
        cmd.add_argument("--max-seconds", required=True, type=int)
        cmd.add_argument("--max-advances", required=True, type=int)
        if name == "inspect":
            cmd.add_argument("--confirm-sha256", required=True)
            cmd.add_argument("--input", required=True)
            cmd.add_argument("--elapsed-seconds", required=True, type=int)
    a = p.parse_args()
    try:
        envelope = plan(a.vault, a.project, a.dispatch_id, a.thread_id,
                        {"max_tokens": a.max_tokens, "max_seconds": a.max_seconds,
                         "max_advances": a.max_advances})
        if a.command == "plan":
            output = envelope
        else:
            monitor = Monitor(envelope, a.confirm_sha256)
            data, sha = read_export(a.input)
            output = monitor.observe(data, sha, a.elapsed_seconds)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, UnicodeError, RecursionError):
        p.exit(2, "Monitor operation refused: invalid plan, reservation or selected evidence\n")
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
