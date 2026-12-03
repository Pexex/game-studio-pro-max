# Native Execution Monitor — offline decision core

This candidate is a deterministic control decision core for one Codex thread, not a live transport adapter. It does not launch, subscribe to, interrupt, or terminate a native session. It never writes a ledger or changes policy. Other host telemetry protocols are not inferred.

## Approved envelope

After explicit reservation and verified binding to an isolated native thread, use the existing reservation to propose a monitor plan with limits no greater than the reservation. Example values are illustrative only. Obtain separate approval of the exact plan digest and verify native account, thread binding, permissions and transport before running a live experiment.

```bash
python -m tools.studio monitor plan --vault /private/vault --project demo --dispatch-id DSP_ID --thread-id THREAD_ID --max-tokens 3000 --max-seconds 60 --max-advances 3
```

The inspect command accepts the same arguments plus --confirm-sha256 PREVIEW_SHA256, --input /private/selected-usage.json and --elapsed-seconds N. It recomputes the plan from the current reservation and policy before inspecting an operator-selected cumulative export in the existing Native Telemetry format. It is a one-shot offline check, not a continuously running monitor.

The Python Monitor class supports repeated observations and clock ticks, latches stop reasons, rejects regressions/mismatches and reports unknown usage as null. Feed complete cumulative exports for a single verified thread, consistent baseline, and monotonic elapsed whole seconds from a trusted controller. Positive counter advances are not request counts. A controller must deliver clock ticks during silence and stop if telemetry is missing or cannot be verified; this core has no timer, I/O loop, transport, watchdog, or autonomous background execution. An external controller must independently verify snapshot freshness, session identity, active turn, and actual stop. No authentication is provided by the digest or operator assertion.

When a limit is reached, telemetry is inconsistent or the clock fails, stop is required and stays latched. A real native controller may request interruption only through the authorized version-matched host interface (for Codex, investigate the documented turn/interrupt or native interrupt_agent mechanism). This core never sends it. Confirm termination separately, preserve final usage including overshoot, and use existing approved settlement/reconciliation. Operator-confirmed stop is not proof of native termination. No hard provider token cap is claimed; in-flight requests and missing or delayed usage can overshoot.

## Future integration

Use a synthetic fixture and fake transport first, then a separately approved isolated native pilot with explicit thresholds, reliable cancellation and stop confirmation. Measure input/output, cached input, number of actual requests, elapsed time and quality; include controller overhead when observable. Do not start new native inference merely to inspect historical telemetry. Prioritize eliminating avoidable rounds; MCP schema filtering affects only the framework server and its relevance to total host overhead must be measured.

## Catalog freshness

Doctor blocks stale native catalogs intentionally (default maximum age one hour). Refresh the observed inventory using the current host's supported discovery, preserve the authorization policy, compare pairs, and stop if allowed pairs disappear or the account cannot be confirmed. Do not edit timestamps or bypass the guard. Run Doctor with the fresh catalog and existing policy before delegation.

## Controller prompt

"Use the reviewed framework revision and approved update/Doctor flow first. Prepare a monitor plan for one verified reserved dispatch and isolated thread, with approved token, elapsed and positive-advance limits. Test with synthetic events only until the native transport is separately authorized. Report stop decisions, gaps, overshoot and unknown metrics. Never report a stop request as a completed interrupt, change policy or settle automatically."
