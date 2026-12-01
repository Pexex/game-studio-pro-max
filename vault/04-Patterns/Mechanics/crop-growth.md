---
id: crop-growth
type: mechanic-pattern
category: life-sim
status: reference
version: 1
route: economy
---
# Crop growth and harvest

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Plot, seed type, moisture, season and growth stage.

## Rule and output
Advance growth by eligible ticks; consume resources; harvest once when mature.

## Tunable parameters
growth ticks; water need; yield; season window. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Define skipped time, withering and repeat harvest; prevent duplicated yield.

## Acceptance tests
Test maturity boundary, drought, season rollover and reload. Record expected versus observed results and environment.

## Skill and delegation
Route: `economy`. Owner: `economy-designer`. Skill: [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md).

## Related patterns
- [day-night](day-night.md)
- [gathering](gathering.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
