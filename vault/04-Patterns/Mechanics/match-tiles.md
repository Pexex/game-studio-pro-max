---
id: match-tiles
type: mechanic-pattern
category: puzzle
status: reference
version: 1
route: balance
---
# Tile matching and cascades

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Grid, tile types, swap rule, match detector and RNG.

## Rule and output
Validate swap; remove matches, apply gravity/refill, repeat under bounded cascade policy.

## Tunable parameters
match length; grid size; tile weights; cascade cap. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No illegal move consumes turn unless designed; handle no available moves.

## Acceptance tests
Test invalid swap, overlap matches, cascades and dead board. Record expected versus observed results and environment.

## Skill and delegation
Route: `balance`. Owner: `systems-designer`. Skill: [balance-math](../../../.agents/skills/balance-math/SKILL.md).

## Related patterns
- [puzzle-state](puzzle-state.md)
- [objective-score](objective-score.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
