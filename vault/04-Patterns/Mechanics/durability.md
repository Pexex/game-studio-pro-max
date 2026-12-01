---
id: durability
type: mechanic-pattern
category: survival
status: reference
version: 1
route: economy
---
# Equipment durability and repair

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Item condition, use events, repair material and break policy.

## Rule and output
Debit condition once per valid use; transition damaged/broken; repair through validated transaction.

## Tunable parameters
max condition; wear/use; repair cost. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No negative condition; define effects on equipped item and cancel.

## Acceptance tests
Test break boundary, failed repair, duplicate use and reload. Record expected versus observed results and environment.

## Skill and delegation
Route: `economy`. Owner: `economy-designer`. Skill: [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md).

## Related patterns
- [inventory](inventory.md)
- [crafting](crafting.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
