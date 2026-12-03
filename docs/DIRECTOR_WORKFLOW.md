# Director workflow — MVP

The offline planner produces a proposed delegation contract, not a running agent. The director selects an explicit domain after interpreting the user request. No keyword guessing or automatic paid inference.

```bash
python tools/studio_director.py "Prototype a tennis swing" --domain 3d --acceptance "Repeatable swing and collision test" --material
python -m unittest discover -s tests -v
```

1. Read AGENTS.md and the current project state.
2. Run planner; inspect owner, reporting line, selected skills and acceptance criteria.
3. Obtain producer approval before consequential changes.
4. Load only listed context paths plus relevant project excerpts.
5. In a host with native subagents, delegate using the selected role contract; otherwise use a serialized handoff.
6. For material tasks, send evidence to the distinct reviewer. A reviewer ID alone is not independent QA.
7. Record actual test results and decisions in the private project vault.

No model calls, network access or paid dependencies in the planner. It never writes to the vault or executes code on behalf of an agent. Cross-domain tasks require separate explicit plans. Use the [local task lifecycle CLI](TASK_LIFECYCLE.md) to persist approved transitions and evidence in a private vault. Native configuration adapters and local scheduling are implemented; actual native execution remains unverified. 45 explicit domains cover the 40 non-coordinator roles. See [Professional roles](PROFESSIONAL_ROLES.md).

## Optional MCP design discovery

Use studio_atlas to find relevant design IDs, studio_compose to propose a dependency-ordered design, and studio_integrate for Godot reference candidates. Inspect reviews and resources views before deciding scope. Use studio_reference to read only the selected pattern, role or skill. The parent session chooses the route, obtains approval, creates a task through the separate CLI and delegates to an available native agent. MCP proposals do not authorize edits or launch agents. See [Studio MCP](STUDIO_MCP.md). New tools implemented but not yet executed or host-validated.

Before native delegation, consult [Adaptive Intelligence](ADAPTIVE_INTELLIGENCE.md). Select task complexity and consequence independently, use deterministic tools where sufficient, and record the actual native model and reasoning setting only if the host exposes them. Never infer availability or override host permissions. Stop repeated failed attempts and escalate with evidence.

## Native task dispatch

After start (owner) or submit (review), use [Native Task Dispatcher](NATIVE_TASK_DISPATCH.md) to build a role-specific handoff from approved scope, fresh native pair and explicit project notes. Confirm the exact host settings and actual permissions before delegating. No nested agents or full-context fork. Inspect the structured result before separate lifecycle transitions. Packet generation is not execution or approval.

## Context routing before handoff

Declare required_context_notes and narrowly scoped context_note_roots in the proposed task before approval. Use studio_context_route to review optional candidates and role-relevant skill suggestions. Do not add unapproved skills or drop required decisions. Enable auto_context only for approved directories; inspect the final pack and compare included-source manifests when resuming. See [Smart Context Router](SMART_CONTEXT_ROUTER.md).

## Token Governor

Configure project-local policy before delegation when budget accounting is needed. Check studio_budget and dispatch preview; reserve explicitly before invoking the native agent, inspect result and settle with actual reported attempt total or unknown. No approval or task transition from accounting. Preserve review capacity and stop on budget or retry gates. See [Token Governor](TOKEN_GOVERNOR.md).

## Reviewed project memory

Specialists propose scoped claims with evidence references and source task. Producer reviews after task closure; hypotheses cannot become active knowledge. Explicitly resolve competing claims and superseded IDs before preparing a new task. Include required_memory_ids in approved plans; no automatic promotion or whole-registry context. See [Shared Memory](SHARED_MEMORY.md).

## Parallel wave

Declare exact read/write scopes and parallel_safe before task approval. Use studio_parallel to preview started tasks, prepare each native packet, reserve the wave atomically, and confirm native permissions before launch. Review and unknown scope remain exclusive. Inspect actual results and settle stopped sessions before transitioning tasks. See [Parallel Orchestration](PARALLEL_ORCHESTRATION.md).

## Evidence-driven optimization

Declare evaluation_group before approval for comparable work. Retain private packets/results, settle every attempt, independently review and close tasks, then record producer quality evidence. Review cohort reports and propose controlled pilots; never silently lower model capability, required context or review. See [Adaptive Optimization](ADAPTIVE_OPTIMIZATION.md).

## Supervised runtime

Use [Studio Director Runtime](STUDIO_DIRECTOR_RUNTIME.md) to inspect the queue, build and confirm a wave, reserve atomically, inspect structured results and settle reported usage. Existing task transitions remain explicit. Keep private wave/result files for optimization and recovery; never launch native agents without operator confirmation.

After reserving a runtime wave, use [Native Host Bridge](NATIVE_HOST_BRIDGE.md) to export a single specialist handoff, record operator-observed session settings and normalize usage before explicit settlement.
