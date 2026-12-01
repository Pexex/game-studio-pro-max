---
id: grid-movement
type: mechanic-pattern
category: tactics
status: reference
version: 1
route: level
---
# Grid movement and pathfinding

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Tile graph, occupancy, movement budget and terrain costs.

## Rule and output
Find a legal path within budget; reserve destination; move and consume cost.

## Tunable parameters
grid topology; movement range; terrain cost. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No crossing blocked tiles or overlapping occupants unless intended.

## Acceptance tests
Test blocked route, equal cost paths and unreachable destination. Record expected versus observed results and environment.

## Skill and delegation
Route: `level`. Owner: `level-designer`. Skill: [level-design](../../../.agents/skills/level-design/SKILL.md).

## Related patterns
- [action-points](action-points.md)
- [cover-line-of-sight](cover-line-of-sight.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
