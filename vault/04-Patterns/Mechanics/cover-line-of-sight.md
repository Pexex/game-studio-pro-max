---
id: cover-line-of-sight
type: mechanic-pattern
category: tactics
status: reference
version: 1
route: level
---
# Cover and line of sight

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
World geometry, observer/target positions, cover markers and visibility.

## Rule and output
Test obstruction and cover facing; compute explicit protection or hit eligibility.

## Tunable parameters
cover classes; ray height; exposure threshold. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Do not confuse visual occlusion with damage mitigation; resolve edge geometry consistently.

## Acceptance tests
Test partial/full cover, flanking and moving targets. Record expected versus observed results and environment.

## Skill and delegation
Route: `level`. Owner: `level-designer`. Skill: [level-design](../../../.agents/skills/level-design/SKILL.md).

## Related patterns
- [health-damage](health-damage.md)
- [grid-movement](grid-movement.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
