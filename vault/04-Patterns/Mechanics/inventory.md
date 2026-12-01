---
id: inventory
type: mechanic-pattern
category: economy
status: reference
version: 1
route: economy
---
# Inventory and capacity

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Item IDs, quantities, capacity, stack rules and ownership.

## Rule and output
Validate add/remove transaction; apply atomically; update stack or slot; reject or explicitly handle overflow.

## Tunable parameters
slots; stack cap; weight limit if applicable. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
No negative counts; no partial mutation on failure; handle unique items and save/load.

## Acceptance tests
Test full inventory, split stack, duplicate transaction and round trip. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `economy`. Owner: `economy-designer`. Related skill: [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md).

## Related patterns
- [crafting](crafting.md)
- [loot-table](loot-table.md)
- [shop](shop.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
