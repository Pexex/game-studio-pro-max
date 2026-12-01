---
id: limited-light
type: mechanic-pattern
category: horror
status: reference
version: 1
route: level
---
# Limited light and visibility

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Light source state, charge, geometry and readability constraints.

## Rule and output
Consume charge only under active condition; illuminate bounded region; provide recovery and alternative cues.

## Tunable parameters
radius; charge rate; minimum visibility. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Critical navigation must remain accessible or recoverable; avoid flashing hazards.

## Acceptance tests
Test depleted light, recharge, occlusion and safe navigation. Record expected versus observed results and environment.

## Skill and delegation
Route: `level`. Owner: `level-designer`. Skill: [level-design](../../../.agents/skills/level-design/SKILL.md).

## Related patterns
- [survival-needs](survival-needs.md)
- [stealth-detection](stealth-detection.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
