---
id: survival-needs
type: mechanic-pattern
category: survival
status: reference
version: 1
route: balance
---
# Survival needs

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Hunger/thirst/temperature state, activity, exposure and resources.

## Rule and output
Update needs on defined time steps; apply bounded consequences and recovery.

## Tunable parameters
decay rate; thresholds; recovery values; time scale. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Avoid unintended death loops; define offline and pause behavior.

## Acceptance tests
Test zero/cap, recovery, threshold crossing and skipped time. Record expected versus observed results and environment.

## Skill and delegation
Route: `balance`. Owner: `systems-designer`. Skill: [balance-math](../../../.agents/skills/balance-math/SKILL.md).

## Related patterns
- [stamina](stamina.md)
- [weather](weather.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
