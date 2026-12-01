---
id: equipment-loadout
type: mechanic-pattern
category: progression
status: reference
version: 1
route: balance
---
# Equipment and loadouts

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Slots, owned items, stat modifiers and compatibility rules.

## Rule and output
Validate ownership/slot; swap atomically; recompute modifiers in stable order.

## Tunable parameters
slot types; equip requirements; modifier order. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No duplicated items or dangling modifiers; define conflicting equipment.

## Acceptance tests
Test swap, incompatible slot, break and save/load. Record expected versus observed results and environment.

## Skill and delegation
Route: `balance`. Owner: `systems-designer`. Skill: [balance-math](../../../.agents/skills/balance-math/SKILL.md).

## Related patterns
- [inventory](inventory.md)
- [durability](durability.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
