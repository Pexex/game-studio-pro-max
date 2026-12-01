---
id: parry-block
type: mechanic-pattern
category: combat
status: reference
version: 1
route: combat
---
# Block and parry

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Incoming attack timing, facing, defense input and resource.

## Rule and output
Resolve parry inside timing window, block under valid guard, otherwise apply ordinary hit.

## Tunable parameters
parry window; block arc; stamina cost; damage multiplier. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Define priority for multiple hits and exact boundary; do not double-apply defense.

## Acceptance tests
Test early/late/perfect defense, rear hit and depleted stamina. Record expected versus observed results and environment.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Skill: [combat-design](../../../.agents/skills/combat-design/SKILL.md).

## Related patterns
- [health-damage](health-damage.md)
- [stamina](stamina.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
