---
id: fog-of-war
type: mechanic-pattern
category: tactics
status: reference
version: 1
route: level
---
# Fog of war

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Map cells, allied observers, visibility and discovery state.

## Rule and output
Update current visibility and previously explored memory; reveal only permitted information.

## Tunable parameters
vision radius; occlusion policy; refresh frequency. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Hidden live state is not leaked through UI or network messages.

## Acceptance tests
Test movement, occlusion, observer removal and rediscovery. Record expected versus observed results and environment.

## Skill and delegation
Route: `level`. Owner: `level-designer`. Skill: [level-design](../../../.agents/skills/level-design/SKILL.md).

## Related patterns
- [grid-movement](grid-movement.md)
- [cover-line-of-sight](cover-line-of-sight.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
