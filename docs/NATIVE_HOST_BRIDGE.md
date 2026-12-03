# Native Host Bridge — supervised portable protocol

This is the offline/manual bridge, not a live client integration. All three hosts use the same dispatch and result contracts. Codex and Claude expose the existing requested-settings preview; Antigravity has no verified per-invocation setting adapter. Never invent a spawn command or silently fall back to a different model. No additional API or dependencies.

## Flow

1. Prepare and reserve a wave with [Studio Director Runtime](STUDIO_DIRECTOR_RUNTIME.md).
2. Export one handoff per reserved dispatch. It rechecks task revision, reservation, current native catalog/policy, budget policy and included context hashes. Use the exact installed role and bounded context in an isolated native session. Confirm included usage and host permissions before launching manually. If anything changes, stop and reconcile the existing reservation rather than launch from stale data.
3. Bind a private operator-observed session reference and effective pair. This is an attestation, not a host-authenticated session ID. Do not store credentials or account IDs.
4. Stop the session. Collect the specialist result and separate operator observation of final settings and usage. The normalized result uses operator-observed values, never agent self-reported usage. Unavailable values stay null. Inspect discrepancies and evidence; settle explicitly with the Runtime.

```bash
python -m tools.studio_host_bridge --vault /private/vault --project demo handoff --wave /private/wave.json --dispatch-id DSP_ID --catalog /private/catalog.json --policy /private/native-policy.json > /private/handoff.json
python -m tools.studio_host_bridge --vault /private/vault --project demo bind-session --wave /private/wave.json --handoff /private/handoff.json --observation /private/start.json --actor executive-producer --confirm-sha256 HANDOFF_SHA256 --catalog /private/catalog.json --policy /private/native-policy.json > /private/session.json
python -m tools.studio_host_bridge --vault /private/vault --project demo collect --wave /private/wave.json --handoff /private/handoff.json --session /private/session.json --result /private/specialist.json --observation /private/end.json > /private/receipt.json
```

Use the actual observed identifiers, not these fictional examples. Start observation:

```json
{"host":"codex","session_ref":"local-session-1","model":"fixture","effort":"low","settings_source":"native-ui","included_usage_confirmed":true,"permissions_confirmed":true}
```

End observation:

```json
{"host":"codex","session_ref":"local-session-1","model":"fixture","effort":"low","settings_source":"native-log","stopped":true,"usage_source":"unavailable","usage":{"input_tokens":null,"output_tokens":null,"cached_input_tokens":null,"reasoning_tokens":null,"total_tokens":null}}
```

Settings/usage sources are native-ui, native-log or unavailable. Start settings must be observed and match the requested pair. End unavailable settings must both be null; unavailable usage must be all null. No token estimate from character counts. If the end pair differs or is unobserved, runtime inspection requires reconciliation. Save the receipt body's normalized_result as a standalone JSON file for the existing inspect-result/settle-result commands; retain original result, session and receipt privately. The receipt is read-only and does not itself settle or transition the task.

## Boundaries

No native process invocation, account authentication, telemetry parser, session uniqueness registry, persistent bridge database, automatic recovery, sandbox or hard token cap. All observation fields are operator assertions; digests are not signatures. Keep one supervising operator; do not reuse a session across dispatches. Repeated read-only export/collection is possible until settlement, which the existing ledger permits only once. A stale/expired catalog at binding or changed task requires manual reconciliation. Source checks are point-in-time, not transactional. Never publish wave, handoff, session or result JSON containing private project data. Actual Codex, Claude Code and Antigravity adapters and end-to-end host validation remain unverified. No live host invoked by automated tests.

Bind the session immediately after selecting/opening the isolated session and before allowing task work. The original specialist result must satisfy the result schema before observation normalization; a malformed self-report is not silently repaired. Collection also compares the saved handoff's core scope, settings, instructions and context against the reserved packet. This is consistency checking, not authentication.

## Compact specialist brief (optional)

For the controller, retain the full handoff JSON and existing bind/collect workflow. After reserve, export only the worker-facing plain text using the same approved inputs:

```bash
python -m tools.studio bridge --vault /private/vault --project demo brief --wave /private/wave.json --dispatch-id DSP_ID --catalog /private/catalog.json --policy /private/native-policy.json > /private/brief.txt
```

This read-only projection performs the same reservation, task, catalog, policy and source checks as handoff. It includes the existing instructions, exact selected context, proposed write/read scope and result template, without the wave/reservation digests, routing preview, budget envelope or controller steps. Give the specialist the brief alone, not the full wave, handoff or ledger. Keep approval, status changes, accounting, telemetry collection and session binding with the controller. The worker returns a single result object; it need not discover administrative tools or print an entire envelope. Do not remove required primary evidence merely to shorten a brief.

Example controller prompt: "Prepare and approve the existing dispatch as documented. Export the full handoff for controller records and a compact brief for the worker. Use the isolated approved native role; supply only the brief as assignment context. Keep administrative operations in the controller. Collect and review evidence, settings and usage separately. Do not claim the brief is a hard context cap or bypass approval."

This does not remove host-injected instructions, installed role definitions, tool schemas or native history. It does not change host permissions, cap inference, guarantee one model request, verify telemetry or prove token savings. Plain text length is not a token count. Use actual measured input/output and equivalent baselines to evaluate the improvement. Keep the brief private like the full handoff.
