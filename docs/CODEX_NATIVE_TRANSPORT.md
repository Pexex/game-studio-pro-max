# Codex Native Transport Adapter — foreground channel

This library connects an already authorized, exclusively owned and initialized binary stdio channel to the scoped Native Execution Controller. It never opens a socket, starts Codex, attaches to Desktop, initializes an account, starts a thread or turn, answers approval requests or changes a ledger. The only permitted outbound message is a scoped turn/interrupt. The owning application must implement actual client initialization, start-response binding, permissions, result capture, final-counter retrieval and quiescence checks separately.

Protocol reference: [Codex app-server README](https://github.com/openai/codex/blob/main/codex-rs/app-server/README.md) and [turn protocol](https://github.com/openai/codex/blob/main/codex-rs/app-server-protocol/src/protocol/v2/turn.rs). Match the installed version, not just upstream main. JSON messages are newline delimited; the interrupt response does not establish termination.

## API and explicit scope

- StdioChannel(reader, writer): exclusive binary streams supplied by owner; bounded line framing (512 KiB), duplicate-key rejection, bounded reader queue, timed interrupt write. A timed-out or failed write poisons the channel; delivery is unknown. Release signals the reader, but the owner must close streams safely and join workers; no automatic process killing.
- interrupt_preview(controller, request_id): exact digest of the reviewed binding, thread, turn and unique request ID. Obtain actual human authorization for the exact interrupt scope before passing the digest. It is not authenticated authorization.
- pump(controller, channel, request_id, approved_interrupt_sha256=...): foreground polling with monotonic clock, silence/usage/time thresholds, bounded message count, one scoped interrupt and finite grace/drain periods. A fresh bound controller is required; begin immediately after the authorized start response. The owning adapter must preserve all earlier notifications and account for start latency; this component does not implement start-response races. No digest means no interrupt transmission. On a blocker the operator must manage the potentially active turn; returning from pump is not cancellation.
- Retain the controller and independently verify final counters, absence of active work and scope before finish(). The pump never calls finish or settles a reservation. A short drain is not proof that all events arrived. EOF or transport failures are incomplete evidence.

Only selected same-turn text/start notifications are ignored by the telemetry pump. Unhandled notifications, foreign messages and server requests fail closed; this conservative adapter is not a complete Codex client. It never grants approval or supplies input. A real host owner must route/handle these events through supported permission workflows before production use. Do not expose a shared channel or disconnect unrelated sessions.

## Validation

Run python -m unittest tests.test_studio_codex_transport -v from the framework checkout. Tests use a synthetic channel and an actual Python child process for byte framing and response correlation. No Codex process, native account or inference is used. These tests demonstrate local transport mechanics, not live cancellation. No new CLI or automatic invocation is installed.

Next: version-matched metadata-only handshake and capability validation in an explicitly owned disposable native process; then separate approval for a bounded isolated live turn, reliable collection/closure and settlement. No paid API or game data. If native authorization, full event routing or safe stop cannot be established, remain blocked.
