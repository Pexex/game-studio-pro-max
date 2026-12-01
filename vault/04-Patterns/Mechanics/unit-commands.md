---
id: unit-commands
type: mechanic-pattern
category: tactics
status: reference
version: 1
route: core-loop
---
# Unit selection and orders

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Selectable units, order queue, target and ownership.

## Rule and output
Validate command; replace or append queue; resolve movement/action and completion.

## Tunable parameters
selection limit; queue cap; formation spacing. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Commands affect only controlled units; invalid targets fail visibly.

## Acceptance tests
Test multi-select, queued orders, cancellation and blocked unit. Record expected versus observed results and environment.

## Skill and delegation
Route: `core-loop`. Owner: `systems-designer`. Skill: [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md).

## Related patterns
- [grid-movement](grid-movement.md)
- [path-routing](path-routing.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
