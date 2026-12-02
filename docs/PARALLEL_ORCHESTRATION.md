# Parallel Orchestration Engine

Local, conservative scheduling and atomic batch admission on the existing Token Governor ledger. No native process launch, worktree creation, merge, inference, new service or paid dependency.

## Explicit task scope

Before task approval, declare parallel_safe: true and exact project-relative read_paths and write_paths (up to 30 each). Include shared build/configuration/assets and generated output dependencies. Both lists must be present and at least one nonempty. The default is exclusive execution; an omitted scope is never assumed safe. Read/read sharing is permitted, read/write and write/write overlap (including case-folded aliases and ancestor paths) is refused. One active reservation per specialist role. Reviews are exclusive in this first version. External shared state, engine imports, symlinks, hardlinks, platform aliases and undeclared dependencies require operator inspection; path comparison is not an OS sandbox.

## Preview and reserve

Configure the existing local budget policy. Explicitly approve/start eligible tasks through studio_tasks, then:

```bash
python -m tools.studio_parallel --vault /private/vault --project demo preview --limit 4
python -m tools.studio_parallel --vault /private/vault --project demo reserve --packet /private/a.json --packet /private/b.json
```

MCP studio_parallel returns the same read-only proposal. Preview prioritizes submitted independent review, then priority and stable task ID; approved-but-not-started tasks remain deferred. Greedy selection is not an optimal schedule. It simulates each allowance against project/task/role budgets, protected review reserves and attempt limits, includes outstanding reservations, and refuses stale required memory. At most four active reservations, configurable smaller preview width. It does not select native model pairs or prepare packets: prepare each with studio_dispatch and confirm current native host/policy, settings and actual permissions. All packets in one batch must use the same host.

Reserve validates every packet and current task, dependency, required memory, budget binding, duplicate ID, scope conflict and outstanding reservation under the existing ledger lock. It saves all reservations in one atomic replacement or none. Single-packet studio_budget reserve uses the same gate. The limit applies to recorded attempts, not untracked native sessions. Do not bypass the governor. Task/memory files are separate from the ledger; recheck immediately before native invocation, and serialize producer changes while launching. No cross-file transaction or host permission grant.

## Finish and recover

Inspect structured results with studio_dispatch inspect; inspect actual file diffs and run appropriate tests independently. Settle each attempt through studio_budget settle after confirming its native session stopped (including failed/abandoned attempts). Unknown usage retains its full token allowance. Never settle a live writer to free its slot. Only then submit work, review, close or retry via the existing task lifecycle. Outstanding reservations with changed task state block new admission until reconciled. Checkpoints preserve recovery context; no automatic resumption, cancellation, file merge or conflict resolution. The operator must stop orphaned sessions and reconcile stale locks; local locks are not distributed locks.

## Validation

Offline tests cover independent scopes, read/write collisions, case aliases, ancestor paths, exclusive review, same role, aggregate budgets, atomic rejection, dependency gates, stale attempts, host mixing, capacity and read-only MCP. Native host validation remains deferred.

Native packets bind the declared read/write scope and separately list permitted write paths. Admission rechecks that declaration. The host must enforce actual permissions; the packet asks the agent to report undeclared source dependencies as blockers. The attached framework and project-note context is separate from project source access.
