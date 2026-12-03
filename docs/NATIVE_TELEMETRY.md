# Native Telemetry — offline candidate

The first adapter consumes an explicitly selected private JSON export of Codex App Server v2 usage notifications. It is not a live listener or raw rollout-log scanner. It does not open a native client, discover session files, collect messages, call inference, alter the ledger or interrupt a turn. No other host format is assumed.

Reference: [App Server events](https://developers.openai.com/codex/app-server) and [v2 notification schema](https://github.com/openai/codex/blob/main/codex-rs/app-server-protocol/schema/json/v2/ThreadTokenUsageUpdatedNotification.json). Check the actual installed client schema before exporting. A future adapter can normalize other versions or providers explicitly.

## Export contract

Use one dispatch and one thread only. Privately select the exact interval; record its observed baseline (zero only if a new thread starts at zero), actual client version, ordered usage notifications and whether the operator confirmed the dispatch scope and session stop. Strip other events, messages, credentials and unrelated records. For this format the five counters use the subset convention: cached input is included in input; reasoning is included in output. Nonzero cache-write counters or incompatible accounting are refused. Do not fabricate baselines, finality or events from missing evidence.

Synthetic example (all values fictional):

```json
{
  "schema_version": 1,
  "host": "codex",
  "dispatch_id": "DSP-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "thread_id": "thread-1",
  "client_version": "fixture-1",
  "baseline": {"inputTokens":0,"cachedInputTokens":0,"outputTokens":0,"reasoningOutputTokens":0,"totalTokens":0},
  "session_stopped": true,
  "scope_confirmed": true,
  "events": [
    {"method":"thread/tokenUsage/updated","params":{"threadId":"thread-1","turnId":"turn-1","tokenUsage":{"last":{"inputTokens":100,"cachedInputTokens":70,"outputTokens":20,"reasoningOutputTokens":5,"totalTokens":120},"total":{"inputTokens":100,"cachedInputTokens":70,"outputTokens":20,"reasoningOutputTokens":5,"totalTokens":120}}}}
  ]
}
```

Run from the framework checkout:

```bash
python -m tools.studio telemetry inspect-codex --input /private/selected-usage.json
```

The report includes the source SHA-256, baseline, final counters, observed difference and coverage. It deduplicates identical consecutive snapshots, refuses counter decreases and incompatible subsets, compares each cumulative advance against the last increment and flags gaps. It never sums cumulative snapshots. Positive advances are not guaranteed to equal request count. A candidate is produced only when the selected interval has positive advances, matching increments and operator-confirmed scope and stop; even then it is not independently authenticated or proof that the source is complete. Missing data remains unknown, not zero. A noncandidate observed difference is diagnostic only. Source and output remain private.

Do not combine parent/child totals unless their scopes are proven disjoint. Do not reuse a thread interval across dispatches. The report does not itself enforce attribution across files or prevent cross-report duplication. It does not update any settled attempt. Use the separate explicitly approved historical reconciliation command in [Token Governor](TOKEN_GOVERNOR.md#historical-reconciliation-candidate) for complete eligible exports. Policy governance remains future work; never reset the historical ledger.

## Controller prompt

"Use deterministic local tools to extract the selected usage notifications for one dispatch and thread, using the installed protocol schema. Record the observed baseline and stop evidence; do not invent missing records. Run telemetry inspect-codex, compare increments and cumulative deltas, report incomplete coverage, and retain the private source and report. Do not change ledger, policy or game files, launch agents, or infer billing or token savings."

The CLI accepts only a bounded regular JSON file (1 MiB, 2,000 events). No live host testing is claimed. See [Token Governor](TOKEN_GOVERNOR.md) and [Native Host Bridge](NATIVE_HOST_BRIDGE.md).

See [Native Execution Monitor](NATIVE_EXECUTION_MONITOR.md) for the offline stop-decision core. No native event subscription or interruption is performed.
