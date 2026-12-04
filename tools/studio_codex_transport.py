"""Bounded foreground transport for an already owned, initialized Codex channel.

No process launch, thread/start, turn/start, approval response or ledger write.
The caller owns the streams, native authorization, turn binding and final evidence.
"""
import json
import queue
import threading
import time

from tools.studio_checkpoint import digest
from tools.studio_telemetry import IDENT, object_without_duplicates

MAX_LINE = 512 * 1024
MAX_MESSAGES = 4096
POLL_SECONDS = 0.1
SEND_SECONDS = 2
# Only selected text notifications can be ignored by this telemetry-only pump.
# A full client must route all other events and server requests safely.
TEXT_EVENTS = {"item/agentMessage/delta", "item/reasoning/summaryTextDelta",
               "item/reasoning/textDelta"}
CONTROL_EVENTS = {"thread/tokenUsage/updated", "turn/completed"}


class TransportError(RuntimeError):
    pass


class StdioChannel:
    """Exclusive binary line streams supplied by caller; no discovery or attachment.

    One bounded reader and at most one writer. If a write times out its delivery
    is unknown; the channel is poisoned and the caller must never retry blindly.
    The stream owner must close/release the streams and join workers at shutdown.
    """
    def __init__(self, reader, writer):
        self.reader, self.writer = reader, writer
        self.inbox = queue.Queue(maxsize=16)
        self.stop = threading.Event()
        self.poisoned = False
        self.writer_thread = None
        self.reader_thread = threading.Thread(target=self._read, daemon=True)
        self.reader_thread.start()

    def _put(self, value):
        while not self.stop.is_set():
            try:
                self.inbox.put(value, timeout=POLL_SECONDS)
                return
            except queue.Full:
                pass

    def _read(self):
        try:
            while not self.stop.is_set():
                line = self.reader.readline(MAX_LINE + 1)
                if not line:
                    self._put(TransportError("transport-eof"))
                    return
                if len(line) > MAX_LINE or not line.endswith(b"\n"):
                    raise TransportError("invalid-frame-boundary")
                try:
                    message = json.loads(line.decode("utf-8"),
                                         object_pairs_hook=object_without_duplicates)
                except (ValueError, UnicodeError, RecursionError) as exc:
                    raise TransportError("invalid-json-frame") from exc
                if not isinstance(message, dict):
                    raise TransportError("invalid-message")
                self._put(message)
        except (OSError, ValueError, TransportError):
            self._put(TransportError("transport-read-failed"))

    def receive(self, timeout):
        if self.poisoned or self.stop.is_set():
            raise TransportError("channel-unavailable")
        try:
            item = self.inbox.get(timeout=timeout)
        except queue.Empty:
            return None
        if isinstance(item, TransportError):
            self.poisoned = True
            raise item
        return item

    def send(self, message, timeout=SEND_SECONDS):
        # This channel is intentionally restricted to interruption requests.
        if (not isinstance(message, dict) or set(message) != {"id", "method", "params"}
                or message["method"] != "turn/interrupt"
                or not isinstance(message["id"], str) or not IDENT.fullmatch(message["id"])
                or not isinstance(message["params"], dict)
                or set(message["params"]) != {"threadId", "turnId"}
                or any(not isinstance(v, str) or not IDENT.fullmatch(v)
                       for v in message["params"].values())):
            raise TransportError("unsupported-outbound-message")
        if self.poisoned or self.stop.is_set() or (
                self.writer_thread is not None and self.writer_thread.is_alive()):
            raise TransportError("channel-unavailable")
        raw = json.dumps(message, separators=(",", ":")).encode("utf-8") + b"\n"
        result = queue.Queue(maxsize=1)

        def write():
            try:
                if self.writer.write(raw) != len(raw):
                    raise OSError("short write")
                self.writer.flush()
                result.put(True)
            except (OSError, ValueError):
                result.put(False)

        self.writer_thread = threading.Thread(target=write, daemon=True)
        self.writer_thread.start()
        try:
            ok = result.get(timeout=timeout)
        except queue.Empty:
            ok = False
        if not ok:
            self.poisoned = True
            raise TransportError("interrupt-delivery-unknown")

    def release(self):
        """Signal reader to stop. Caller still owns and must close streams."""
        self.stop.set()

    def join(self, timeout=1):
        self.reader_thread.join(timeout)
        if self.writer_thread is not None:
            self.writer_thread.join(timeout)
        return not self.reader_thread.is_alive() and (
            self.writer_thread is None or not self.writer_thread.is_alive())


def interrupt_preview(controller, request_id):
    if controller.turn is None or controller.closed or not isinstance(request_id, str) or not IDENT.fullmatch(request_id):
        raise ValueError("Bound open turn and unique request ID required")
    body = {"binding_sha256": controller.envelope["binding_sha256"],
            "thread_id": controller.thread, "turn_id": controller.turn,
            "request_id": request_id, "method": "turn/interrupt"}
    return {"scope": body, "sha256": digest(body), "authorization": "none"}


def pump(controller, channel, request_id, *, approved_interrupt_sha256=None,
         grace_seconds=5, drain_seconds=1, clock=time.monotonic):
    """Run a foreground event pump for one already-started, bound turn.

    Without separate exact interruption approval, stop-required returns to the
    operator instead of sending. Never retry uncertain delivery. A terminal
    notification is not final scope confirmation. Caller retains controller and
    must obtain verified final counters and quiescence before finish().
    """
    if (controller.turn is None or controller.closed or controller.terminal is not None
            or controller.interrupt is not None or controller.elapsed != 0
            or controller.events or controller.reasons
            or type(grace_seconds) is not int or not 1 <= grace_seconds <= 60
            or type(drain_seconds) is not int or not 1 <= drain_seconds <= 10):
        raise ValueError("Fresh bound controller and bounded grace/drain required")
    preview = interrupt_preview(controller, request_id)
    if approved_interrupt_sha256 is not None and approved_interrupt_sha256 != preview["sha256"]:
        raise ValueError("Interrupt approval digest mismatch")
    started = clock()
    previous = started
    stop_at = terminal_at = None
    sent = False
    attempted = False
    messages = 0
    ignored = 0
    blocker = None

    while True:
        current = clock()
        if current < previous:
            controller.reason("transport-clock-regressed", integrity=True)
            blocker = "clock-regressed"
            break
        previous = current
        elapsed = int(current - started)
        controller.tick(elapsed)
        if controller.terminal is not None:
            if terminal_at is None:
                terminal_at = current
            if current - terminal_at >= drain_seconds:
                break
        elif controller.reasons:
            if stop_at is None:
                stop_at = current
            if not attempted:
                if approved_interrupt_sha256 is None:
                    blocker = "interrupt-approval-required"
                    break
                request = controller.next_interrupt(request_id)
                if request is not None:
                    attempted = True
                    try:
                        channel.send(request, SEND_SECONDS)
                        sent = True
                    except (TransportError, OSError):
                        controller.reason("interrupt-delivery-unknown", integrity=True)
                        blocker = "interrupt-delivery-unknown"
                        break
            if current - stop_at >= grace_seconds:
                blocker = "terminal-not-observed"
                break
        if messages >= MAX_MESSAGES:
            controller.reason("transport-message-capacity", integrity=True)
            blocker = "message-capacity"
            break
        try:
            message = channel.receive(POLL_SECONDS)
        except (TransportError, OSError):
            controller.reason("transport-read-failed", integrity=True)
            blocker = "transport-read-failed"
            break
        if message is None:
            continue
        messages += 1
        # Use the time of receipt, not the previous polling instant.
        current = clock()
        if current < previous:
            controller.reason("transport-clock-regressed", integrity=True)
            blocker = "clock-regressed"
            break
        previous = current
        elapsed = int(current - started)
        controller.tick(elapsed)
        if not isinstance(message, dict):
            controller.reason("malformed-transport-message", integrity=True)
            continue
        method = message.get("method")
        params = message.get("params")
        if method is not None and "id" in message:
            # Approval/interaction requests are NOT notifications. Never answer
            # them automatically; stop this scoped activity and escalate.
            controller.reason("server-request-needs-operator", integrity=True)
        elif "id" in message:
            try:
                controller.receive_interrupt_response(message)
            except (ValueError, TypeError, KeyError):
                controller.reason("unexpected-response", integrity=True)
        elif method in CONTROL_EVENTS and isinstance(params, dict):
            controller.feed({"method": method, "params": params}, elapsed)
        elif method in TEXT_EVENTS and isinstance(params, dict) and (
                params.get("threadId") == controller.thread
                and params.get("turnId") == controller.turn):
            ignored += 1
        elif method == "turn/started" and isinstance(params, dict) and (
                params.get("threadId") == controller.thread
                and isinstance(params.get("turn"), dict)
                and params["turn"].get("id") == controller.turn):
            ignored += 1
        else:
            controller.reason("unhandled-or-foreign-notification", integrity=True)

    if blocker is not None:
        controller.reason("transport-incomplete", integrity=True)
    return {"status": controller.status(), "messages_received": messages,
            "ignored_scoped_text_or_start": ignored, "interrupt_write_attempted": attempted,
            "interrupt_flushed": sent, "blocker": blocker,
            "final_evidence_ready": False, "authorization": "none",
            "limitations": "Flush is not acknowledgement; terminal is not quiescence. "
                           "Caller must verify final counters and closure. "
                           "No launch, final settlement, or hard provider cap."}
