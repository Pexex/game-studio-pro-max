# Incremental Session Accounting — offline correction

A reused native session can incur substantial new input/output usage even without creating a child agent. Attribute the difference between verified cumulative snapshots for a selected closed turn interval, not the lifetime total. This candidate is a post-execution accounting component only, not an adapter that captures a baseline, launches work, monitors continuously, interrupts a turn, or settles a live reservation.

## Preconditions

Use only an existing settled owner attempt with unknown usage and no outstanding project reservations. Preserve the attempt outcome, reservation, timestamps, task state and policy. A direct or virtual specialist execution still needs its own approved scope, budget admission and a valid accounting/settlement procedure before execution; this correction does not provide current-session reservation or result collection. Do not use this command to circumvent those missing integrations.

Select an explicit private JSON export (bounded by the existing telemetry reader). Exact top-level fields:

- schema_version: 1
- mode: direct or virtual-specialist
- closed_turns_confirmed: true only with evidence that every selected turn has ended and final counters are available
- scope_disjoint_confirmed: true only after confirming no other task, controller work, delegated child, previous known settlement or other project has already claimed these counters
- turn_ids: ordered unique native turn IDs in the interval
- telemetry: existing Codex v2 telemetry export (see NATIVE_TELEMETRY.md); scope_confirmed true, session_stopped false for the reused session, exact baseline before the selected work and all matching notifications through the final observed counters.

The normal adapter deliberately reports a reused session as not stopped. Here only closed turns are attested; the only permitted coverage reason is session-stop-unconfirmed. Positive complete increments are required; gaps, counter resets, mixed or out-of-order turns and ambiguous attribution are refused. An initial replay of the baseline must not introduce an unrelated turn. Cached input and reasoning remain subsets, not additional tokens. Preserve source files and evidence of actual settings and boundaries privately. These declarations are not independently authenticated.

## Preview and apply

```bash
python -m tools.studio budget --vault /private/vault --project demo session-reconcile --input /private/interval.json
python -m tools.studio budget --vault /private/vault --project demo session-reconcile --input /private/interval.json --apply --actor executive-producer --confirm-sha256 PREVIEW_SHA256 --approval-ref PRIVATE_APPROVAL
```

Review the exact preview before applying. The digest binds the resolved vault, dispatch, original attempt, policy, ledger, interval and source. Apply rechecks under the existing budget lock and updates the same ledger atomically. Replaying the same evidence and approval is a no-op; conflicting attribution is rejected. Actual usage above reservation is recorded rather than capped; incomplete evidence retains the reservation amount.

Ledger schema 3 extends schema 2 reconciliation with an interval record (mode, normalized baseline/final counters, hashed turn references and disjoint-scope assertion). Schema 1 and 2 remain readable. Older revisions cannot read schema 3; retain a private backup and do not downgrade or manually rewrite it. Whole-thread historical reconciliation and interval accounting cannot share an attributed thread in the same project. Multiple positive intervals of the same thread can be recorded only if counters do not overlap or regress, including subset deltas across gaps, and no turn digest is reused. Evidence and source digests remain unique across both reconciliation modes. Ordinary settlements preserve the interval records. This does not detect prior known settlements lacking attribution, cross-project reuse, altered logs or dishonest attestations. No ledger schema provides tamper-proof authentication.

## Next gate

Implement pre-execution binding of a known baseline, live event collection, exact turn closure, and runtime settlement with verified usage scope before claiming direct/virtual execution is operational. Use disposable synthetic fixtures first. Do not run native inference simply to test a parser or mutate the actual project ledger without a distinct approval. See ADAPTIVE_DELEGATION.md and NATIVE_EXECUTION_MONITOR.md.
