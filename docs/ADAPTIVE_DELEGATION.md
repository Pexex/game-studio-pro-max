# Adaptive Delegation Governor — hybrid advisory planning

Selecting a specialist role does not imply opening a new native session. Use this read-only gate after preparing the task plan and before selecting native execution. Existing task lifecycle, runtime reservations, model/effort resolution and independent review still apply.

## Modes

- T0: a known read-only deterministic operation covers the requested task. Any mandatory independent review is separate.
- Direct: current authorized agent is capable; no extra owner session.
- Virtual specialist: current agent selectively adopts the existing task's role/skill context. This is NOT another agent or independent review.
- Delegated: propose an isolated native specialist when justified by capability, scope and aggregate cost.
- Studio: propose a multi-domain workflow only when cross-domain need is declared and its aggregate estimate fits the budget.

A direct or virtual worker must use the existing approved scope, intelligence profile, required context/evidence and acceptance criteria. Do not self-review a task requiring independent review. Mode advice does not authorize native execution or replace the existing dispatch pipeline. Accounting for current-session incremental consumption and multi-owner studio execution is not implemented by this gate. If the actual execution cannot be safely accounted for and stopped, remain blocked.

## Example (illustrative estimates, not defaults)

```json
{
  "schema_version": 1,
  "host": "codex",
  "operation": "implement",
  "complexity": "routine",
  "risk": "low",
  "cross_domain": false,
  "uncertain": false,
  "material": false,
  "specialty_needed": true,
  "t0_operation": null,
  "t0_covers_task": false,
  "reviewer_available": false,
  "options": {
    "virtual-specialist": {
      "owner_tokens": 1000,
      "coordination_tokens": 200,
      "review_tokens": 0,
      "capability_confirmed": true,
      "scope_confirmed": true,
      "basis_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    }
  }
}
```

```bash
python -m tools.studio delegation --vault /private/vault --project demo --task-id TASK_ID --request /private/delegation.json
```

Use explicit estimates for all applicable modes; null is unknown, never zero. Include all incremental owner, coordination (including administration/evaluation) and independent review tokens. The basis digest identifies private evidence, not verified estimates. Current capability/scope/availability are operator assertions. A cognitive estimate must include positive owner usage. Nonzero review usage is mandatory for every cognitive option with a declared reviewer or high/critical risk/material changes. Missing mandatory reviewer blocks advice. Risk, complexity, uncertainty and prior failures feed the existing intelligence profile. Two failed owner attempts stop instead of changing modes to evade retries.

The gate checks existing local owner/review admission and fixed reservation allowances conservatively; it rejects estimates larger than their attempt allowances, even if a mode might eventually use a different accounting design. It checks combined project/task capacity; no per-role multi-owner reservations are created. Among eligible options it minimizes estimated total and breaks ties in favor of fewer native sessions. An unavailable estimate, budget or capability never grants fallback permission. For T0, require exact supported operation coverage and retain independent review and its budget when needed. No tool is run by this module.

The decision binds task, active budget policy, ledger and request digests. It is an advisory snapshot, not authenticated approval, a reservation or proof of actual host settings. Revalidate all inputs and use approved context, catalog and runtime workflows before execution. Do not bypass a blocked budget by working in an existing chat. The module does not automatically intercept legacy runtime calls; adoption is explicit in the controller workflow. Measure real end-to-end cost before changing any default or ranking.
