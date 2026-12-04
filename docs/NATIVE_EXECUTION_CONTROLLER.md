# Native Execution Controller — scoped single-turn integration

The controller connects a reviewed reservation/baseline binding, the existing cumulative telemetry analyzer and the stop-decision core. It does not start or connect to Codex, control an existing desktop session, or write the ledger. It prepares at most one interrupt request for the owning transport to transmit. The included CLI is an offline replay; no native inference, API key or server is required.

The Codex v2 app-server protocol uses thread/tokenUsage/updated and turn/completed, and a turn/interrupt request addressed to a particular thread and turn. See [upstream app-server protocol](https://github.com/openai/codex/tree/main/codex-rs/app-server). Match the actual installed version before connecting a transport. Do not confuse successful interrupt acknowledgement with a terminal notification or terminal notification with verified cessation of all child/tool activity.

## Pre-execution binding

A selected private request JSON contains exactly schema_version (1), dispatch_id, thread_id, client_version, mode (dedicated/direct/virtual-specialist), baseline (five native cumulative counter fields, as in NATIVE_TELEMETRY.md), limits (max_tokens/max_seconds/max_advances), silence_seconds (1–300, at most max_seconds), scope_confirmed (true). Obtain the baseline immediately before the proposed turn from the same scoped native session. A reservation must already exist. Confirm exact task/permissions, actual model/effort, disjoint accounting and no active competing work separately.

```bash
python -m tools.studio controller bind --vault /private/vault --project demo --request /private/binding.json
python -m tools.studio controller replay --vault /private/vault --project demo --request /private/binding.json --confirm-sha256 REVIEWED_BINDING_SHA --script /private/replay.json
```

Replay recomputes the binding and checks the digest. Script: turn_id, steps, final (null or object with final_counts, final_scope_confirmed, no_active_work_confirmed, session_stopped_confirmed). Steps are selected event (kind, message, elapsed), tick (kind, elapsed), interrupt-response (kind, response). Elapsed values are monotonic integer seconds. Use synthetic records and disposable reservations only for tests. The returned prepared_requests are simulated, never sent. Report incomplete runs instead of claiming termination.

## Owning transport integration contract

After explicit authorization, an external adapter must verify and exclusively own the initialized connection, obtain the actual turn ID returned for the approved start and call attach_turn once. Route only this thread/turn's selected usage and terminal messages to feed; do not discard required events. Call tick regularly with a trusted monotonic clock even during silence. A duplicate snapshot does not refresh the positive-advance timer. Limits and integrity errors latch stop. No further native work may be started while stopping.

When next_interrupt returns a request, the adapter may send it over the already authorized connection with a unique request ID and deliver its response. Never send it twice automatically. Handle approval requests and other events through the ordinary host safety workflow; this component does not approve tools, commands or writes. A failed or missing response requires operator escalation. Never kill a shared client process. The controller has no I/O loop, timer, transport, or independent knowledge of the true turn identity.

Keep collecting same-turn telemetry through the terminal event and final counters. finish requires matching final counters, explicit confirmation of complete disjoint scope and no active work; dedicated sessions also require actual session stop. Reused sessions must remain marked not stopped and produce the closed-turn interval format accepted by SESSION_ACCOUNTING.md. A gap, malformed event or foreign turn prevents final evidence. The returned outcome is a candidate, not task acceptance or settlement. Preserve all evidence privately, including failure and overshoot; use the separate approved settlement/correction procedure. Unknown usage retains reservation. No authentication or hard provider limit is established.

## Validation boundary

The synthetic tests exercise threshold and silence decisions, deduplication, late usage, wrong turn, interrupt acknowledgement versus terminal status, scope and final counters. Actual host connection ownership, native collection timing, cancellation, child process closure, provider usage and current-session reservation/settlement remain unverified. Do not start a native benchmark until those blockers are addressed or explicitly reviewed. This is not an autonomous background service.

See [Codex Native Transport Adapter](CODEX_NATIVE_TRANSPORT.md) for a foreground pump and bounded stdio channel. Actual native connection initialization and turn start remain external.
