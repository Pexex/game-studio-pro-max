---
id: dash-dodge
type: mechanic-pattern
category: traversal
status: reference
version: 1
route: combat
---
# Dash and dodge

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Direction, action state, charge/resource and collision mask.

## Rule and output
Commit a bounded movement burst; optionally grant explicitly timed invulnerability; end at collision or duration.

## Tunable parameters
distance; duration; recovery; invulnerability interval. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Do not tunnel through solid obstacles; reject invalid state without debiting twice.

## Acceptance tests
Test wall, interrupted dash, empty resource and invulnerability boundary. Record expected versus observed results and environment.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Skill: [game-feel](../../../.agents/skills/game-feel/SKILL.md).

## Related patterns
- [movement](movement.md)
- [stamina](stamina.md)
- [cooldown](cooldown.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
