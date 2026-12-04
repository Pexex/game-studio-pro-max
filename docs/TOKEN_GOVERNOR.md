# Token Governor — local accounting and admission

Opt-in, project-local, standard-library-only accounting. No inference, paid API, provider quota query, native generation cap or permission change. The operator chooses budgets; no universal defaults. All numbers below are illustrative, not recommendations or measured usage.

## Configure before dispatch

Create a private .studio-budget directory inside the project's 03-Projects/<project> directory and save policy.json:

```json
{
  "schema_version": 1,
  "project_tokens": 30000,
  "task_tokens": 12000,
  "role_tokens": 20000,
  "owner_attempt_tokens": 4000,
  "review_attempt_tokens": 3000,
  "project_review_reserve": 6000,
  "task_review_reserve": 3000,
  "max_attempts_per_phase": 3
}
```

Project allowance is cumulative for this ledger; task allowance covers both owner and reviewer; role allowance is per role across tasks. Owner admission preserves a project-wide review pool and, for tasks with a reviewer, a task review reserve. Reviews may use that pool. These are floors for owner admission, not a guarantee that every future review fits (role limits, overruns and other reviews still matter). No automatic time reset. Adjust policy explicitly when necessary; existing usage remains. Do not commit private ledgers or delete them to reset consumption. A missing policy in an existing budget directory fails closed. Existing projects without the directory retain unconfigured legacy behavior.

## Preview, reserve, settle

Dispatcher automatically reads configured policy and checks cumulative reported usage plus held reservations, pending attempts and phase attempt limit. Prior failed/abandoned attempts feed the existing intelligence router; two failures stop escalation even if the policy allows three attempts. No silent model downgrade or dropping required context. A preview is read-only, not a reservation.

After reviewing the dispatch packet, explicitly reserve through the local CLI before invoking the native agent:

```bash
python -m tools.studio_budget --vault /private/vault --project demo reserve --packet /private/packet.json
python -m tools.studio_budget --vault /private/vault --project demo settle --dispatch-id DSP-... --outcome completed --total-tokens 1200
python -m tools.studio_budget --vault /private/vault --project demo report
```

Use the actual dispatch ID and total reported by the native client for that attempt (not cumulative session usage). Omit --total-tokens when unavailable. Outcomes completed, failed, abandoned are operator reports, not task acceptance. Inspect the agent result separately using studio_dispatch inspect. Settlement is possible after task state changes so accounting does not lose usage. A missing total retains the full reservation, including abandoned attempts; this is a conservative allowance, not actual usage. Actual overruns are recorded in full and can block future admissions. Unknown historical usage can be corrected only by explicit approved reconciliation.

Reservation rechecks task revision, phase, dependencies, packet integrity, policy digest, attempt number and current capacity under an exclusive local lock. Duplicate dispatch IDs are refused. One unsettled attempt per task. A crashed process may leave ledger.lock; inspect and reconcile before manually removing a stale lock. Atomic replacement avoids partial writes, but no distributed lock, signature, tamper-proof audit or hard host enforcement. A trusted operator can bypass local controls; the native client must honor the workflow. Ledger limited to 1000 attempts / 1 MiB; no rollover implemented.

MCP studio_budget reports aggregates only. No write tools. Native handoff still requires actual approval, model/effort verification and host permissions. Never claim a reservation is a measured token count or that reported totals capture all parent/session/tool overhead. Operator-reported native pilots do not establish complete telemetry coverage or enforcement.

## Concurrent admission

Single and batch reservations share the same ledger lock, enforce a maximum of four active recorded attempts, and refuse conflicting or undeclared concurrent scopes. Review remains exclusive. Batch admission is all-or-none; settle only after confirming native execution has stopped. See [Parallel Orchestration](PARALLEL_ORCHESTRATION.md).

## Native telemetry and historical accounting — validation requirements

A reservation is a local admission envelope, not a generation cap. Missing-usage settlement retains a reservation and may undercount or overcount actual usage. Do not assume a historical ledger with unknown attempts measures consumption. Do not enlarge allowances merely to make an apparently exhausted ledger pass admission. Obtain explicit producer approval for each policy change (including reduction of review protection), recording old/new policy digests and the approval reference privately. The current implementation does not authenticate such approval or provide historical reconciliation.

Codex App Server documents the [thread/tokenUsage/updated event](https://developers.openai.com/codex/app-server), turn completion and model rerouting notifications. Actual availability, schema and visibility into child threads depend on the installed client and transport. Do not assume a parent subscription sees all child events. A future adapter should use documented version-matched fields; local log parsing is a separate, explicitly authorized fallback, not a stable API. Read only selected session records; never collect unrelated conversations or credentials. Native client metadata is not an independent service attestation.

Before importing any observed usage, identify each dispatch, native thread/turn and baseline/final counter, verify scope and completion, and distinguish cumulative snapshots from incremental events. Deduplicate repeated snapshots; never sum cumulative totals or overlap parent/child usage without proving their scopes are disjoint. Preserve cache input as a subset of input and reasoning tokens as a subset of output where the source schema defines them that way. Record input, cached input, output, reasoning (if available), total, coverage, source digest and provenance separately. Keep raw token counts separate from billing, subscription quota and monetary cost. Unknown or incomplete data is not zero.

The historical reconciliation candidate below uses locked, atomic, explicitly approved amendments. Policy-change governance is provided by the optional adoption/change workflow below.

For controlled calibration, begin with deterministic local evidence extraction where sufficient, a bounded context packet, and the minimum relevant specialists. Inspect context volume, tool-output size and number of requests, not just requested model/effort. Measure each attempt and coordinator separately where possible; use sequential admission to protect review capacity. A native interruption mechanism, if supported and authorized, may provide a best-effort stop after a threshold; it is not a guarantee against overshoot during an in-flight request. A threshold in a prompt is advisory only. If telemetry or enforcement cannot be observed, disclose this before any new spend. Compare quality and consumption against an equivalent single-agent baseline before making efficiency claims. See [calibration prompt](PROMPTS.en.md#9-calibrate-delegation-reasoning-and-budget).

The [offline Native Telemetry inspector](NATIVE_TELEMETRY.md) now implements bounded selected Codex v2 export inspection and candidate reports; it does not implement live monitoring or policy enforcement.

## Historical reconciliation (candidate)

Use a complete operator-confirmed selected export from [Native Telemetry](NATIVE_TELEMETRY.md), with one dispatch and one native thread. Preview reprocesses the source, checks the existing ledger, and reports the old charge, new charge and resulting project balance. A negative balance is intentional when actual reported consumption exceeded allowance. Confirm attribution, scope, completeness and actual producer approval before applying.

```bash
python -m tools.studio budget --vault /private/vault --project demo reconcile --input /private/selected-usage.json
python -m tools.studio budget --vault /private/vault --project demo reconcile --input /private/selected-usage.json --apply --actor executive-producer --confirm-sha256 PREVIEW_SHA256 --approval-ref PRIVATE_APPROVAL_REF
```

Only settled attempts with unknown totals are eligible; no outstanding reservations may exist for a new correction. The digest binds the exact source-derived evidence, original row, ledger, policy, project and vault. The approval reference must be a short private identifier, not credentials. The producer must actually approve; the actor flag and reference are not authenticated. A single locked atomic ledger write stores the reported total plus reconciliation metadata, leaving reservation, outcome and original settlement timestamp intact. Exact replay is a no-op with the original digest and approval reference; changed evidence is refused. For conservative attribution, only one reconciliation per native thread per project is allowed, even for disjoint intervals. Evidence reused from already-known settlements or another project cannot be detected automatically; operator must verify disjointness. No historical correction of already-known totals or cross-provider adapter is provided. No policy is modified.

Version 1 ledgers remain readable. First amendment writes schema version 2, including per-attempt reconciliation metadata, and normal new reservations/settlements retain that metadata. Older framework revisions refuse version 2; do not downgrade or remove metadata. Preserve an authorized private backup of the ledger and source exports. A checksum is not a signature, and this is not tamper-proof audit storage. New admission uses the corrected total, including overruns. This does not change billing or guarantee a hard generation cap.

## Budget policy governance (candidate)

The existing plain schema-1 policy remains readable as a legacy-unverified policy. Opt in by copying its current values to an operator-selected private proposal and previewing adoption. Adoption preserves values and records a baseline; it does not retroactively ratify previous changes. Only after adoption may a changed proposal be approved. Initial budget creation is still the existing setup flow.

```bash
python -m tools.studio budget --vault /private/vault --project demo policy
python -m tools.studio budget --vault /private/vault --project demo policy --input /private/proposed-policy.json --reason "Explicit justification"
python -m tools.studio budget --vault /private/vault --project demo policy --input /private/proposed-policy.json --reason "Explicit justification" --apply --actor executive-producer --confirm-sha256 PREVIEW_SHA256 --approval-ref PRIVATE_APPROVAL_REF
```

Show the exact old/new values, remaining allowance, review-reserve reductions, and preview digest. Approval must be actual, specific and external to the command. A new approval reference is required for each decision. The preview binds policy document, ledger snapshot, vault, project and justification. No active reservations may exist. A single locked atomic write replaces policy.json with a schema-2 wrapper containing the active schema-1 policy and its bounded approval history; the ledger is not changed. The active policy is returned in the existing shape by budget state/report and used by the Governor. Direct edits to the active values or history without matching chain data are refused. Subsequent changes use another plain schema-1 proposal; never edit the wrapper manually. Older versions will reject the wrapper. Keep a private backup.

This is local consistency and an explicit workflow, not authentication or an OS security boundary. A privileged writer could replace or delete the entire file, downgrade to a plain policy, forge history, or bypass the framework. Legacy mode remains supported; this candidate does not enforce mandatory adoption, detect complete rollback or authenticate the producer. Use host permissions and private versioned backups to protect policy files. Native model policy governance is not included. No automatic budget increases, reset, or hard native token cap.

## Reused-session interval correction

See [Incremental Session Accounting](SESSION_ACCOUNTING.md) for the explicitly approved schema-3 correction of settled unknown owner usage from attested closed turns. It does not provide a live reservation, monitor or current-session settlement path.
