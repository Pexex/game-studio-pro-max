# Studio Director Runtime

A supervised local workflow joining the existing task, context, intelligence, model discovery, memory, budget and parallel admission layers. It does not launch native agents or claim to control host quotas. No inference API, new dependencies or paid services.

## 1. Inspect and plan

Use the existing task lifecycle to create, approve and explicitly start tasks. Reviews are derived from submitted state, never selected by a caller. Configure the Token Governor and current native catalog/capability policy first. Save an explicit request in a private JSON file:

```json
{"host":"codex","tasks":[{"task_id":"TASK-<32 hex digits>","complexity":"standard","risk":"low","required_notes":["State.md"],"auto_context":true}]}
```

Up to four distinct tasks in the same host; optional fields: optional_notes, operation, cross_domain, uncertain, auto_context. Explicit selection, not automatic scheduler selection. Runtime sorts reviews first then priority and task ID, simulates the real admission checks against the aggregate ledger, and refuses the entire wave on a blocked member. No state writes.

```bash
python -m tools.studio_runtime --vault /private/vault --project demo status
python -m tools.studio_runtime --vault /private/vault --project demo plan --request /private/request.json --catalog /private/catalog.json --policy /private/native-policy.json > /private/wave.json
```

Keep the complete wave privately before reservation. It contains context bodies. MCP studio_runtime_status and studio_runtime_wave are read-only; the latter returns only a compact summary and wave digest, not complete packets. Use CLI plan for portable packets.

## 2. Confirm and reserve

Inspect scope, task revision, role, model/effort, required evidence, and proposed token allowance. Copy the exact wave_sha256 from the saved bundle. The producer explicitly confirms it:

```bash
python -m tools.studio_runtime --vault /private/vault --project demo reserve --wave /private/wave.json --catalog /private/catalog.json --policy /private/native-policy.json --actor executive-producer --confirm-sha256 WAVE_SHA256
```

Rebuild the wave from current inputs and compare the full bundle. Any changed task, context, catalog, native policy, budget policy or ledger requires a fresh plan. reserve_many rechecks task/memory/budget/conflict gates under its existing lock and commits one ledger update. This is not a filesystem transaction across notes, model settings and task files; concurrent changes remain possible. Keep a single supervising operator, recheck inputs immediately before native launch. Digests detect inconsistencies, not malicious edits or identity. Native launch is manual, with explicit host permission and included usage confirmation.

## 3. Receive and settle

Save the structured result for a single packet. After stopping the native session, inspect it:

```bash
python -m tools.studio_runtime --vault /private/vault --project demo inspect-result --wave /private/wave.json --result /private/result.json
python -m tools.studio_runtime --vault /private/vault --project demo settle-result --wave /private/wave.json --result /private/result.json --actor executive-producer --confirm-sha256 SETTLEMENT_SHA256 --outcome completed --session-stopped
```

The result must match an outstanding reservation and unchanged task revision. Completed accounting is allowed only for structurally reconciled completion; failed/abandoned remain explicit choices. Unknown reported usage retains full allowance. Settlement digest binds the reservation and result, not actual telemetry. No auto-submit, auto-accept, auto-retry or auto-close. Inspect actual diffs and tests, then use studio_tasks transitions. Retain packets and results for Adaptive Optimization. If the session disappeared, result is malformed or task changed, stop native work and reconcile using existing Token Governor settlement CLI; do not clear ledger locks or fabricate usage.

## 4. Recovery and limitations

The ledger is the existing source of reservation state, not a new runtime database. Repeated reserve/settle is refused. If a receipt is lost after a successful write, inspect status/ledger and the original wave; do not re-reserve. No automatic recovery, task transaction, native session ID, process launch, hard token cap, filesystem sandbox, or proof of acceptance. The status view suggests next steps based on lifecycle and ledger, not proof that a particular completion belongs to the current review cycle. Use manual evidence review. Native pilot remains deferred.

The confirmed ledger and budget policy digests are also checked inside the reservation lock. Status preserves outstanding reservation IDs when scheduling is blocked by stale task state. MCP wave summaries show at most three write paths per packet and the full count; inspect the complete CLI bundle before approval. This does not make notes or task files transactional.

For the manual native session handoff, observation and result normalization protocol, see [Native Host Bridge](NATIVE_HOST_BRIDGE.md). This is not an automatic launcher.
