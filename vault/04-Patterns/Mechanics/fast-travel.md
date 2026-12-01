---
id: fast-travel
type: mechanic-pattern
category: traversal
status: reference
version: 1
route: level
---
# Fast travel and landmarks

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Discovered destinations, travel eligibility and current world state.

## Rule and output
Validate destination and restrictions, resolve travel cost/time, relocate and restore safe control.

## Tunable parameters
discovery flags; time cost; cooldown; arrival radius. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No destination inside an invalid collider; preserve world-event order.

## Acceptance tests
Test locked destination, interrupted request, arrival and saved discovery. Record expected versus observed results and environment.

## Skill and delegation
Route: `level`. Owner: `level-designer`. Skill: [level-design](../../../.agents/skills/level-design/SKILL.md).

## Related patterns
- [day-night](day-night.md)
- [save-checkpoint](save-checkpoint.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
