---
id: base-defense
type: mechanic-pattern
category: survival
status: reference
version: 1
route: combat
---
# Base defense threats

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Defended structures, threat budget, approach paths and wave conditions.

## Rule and output
Select reachable threat route; attack valid structures; end wave on explicit criteria.

## Tunable parameters
threat budget; wave cadence; structure HP. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Avoid impossible spawn paths and unstoppable accumulation.

## Acceptance tests
Test destroyed target, blocked route, reset and wave end. Record expected versus observed results and environment.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Skill: [encounter-design](../../../.agents/skills/encounter-design/SKILL.md).

## Related patterns
- [construction](construction.md)
- [encounter-waves](encounter-waves.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
