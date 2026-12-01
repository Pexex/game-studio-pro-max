---
id: skill-tree
type: mechanic-pattern
category: progression
status: reference
version: 1
route: progression
---
# Skill tree and prerequisites

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Node graph, points, unlock requirements and respec policy.

## Rule and output
Validate prerequisites and cost; grant unlock atomically; reverse legal respec dependencies.

## Tunable parameters
point cost; max ranks; prerequisites; respec cost. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Reject cycles, orphaned unlocks and overspending.

## Acceptance tests
Test prerequisite, max rank, respec and migration. Record expected versus observed results and environment.

## Skill and delegation
Route: `progression`. Owner: `systems-designer`. Skill: [progression-design](../../../.agents/skills/progression-design/SKILL.md).

## Related patterns
- [progression](progression.md)
- [ability-gates](ability-gates.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
