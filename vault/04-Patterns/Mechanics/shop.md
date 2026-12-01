---
id: shop
type: mechanic-pattern
category: economy
status: reference
version: 1
route: economy
---
# Shop and trade transaction

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Buyer/seller balances, stock, price and inventory capacity.

## Rule and output
Quote price and quantity; validate resources and stock; commit exchange atomically.

## Tunable parameters
unit price; stock; restock interval; rounding policy. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Reject negative quantity and insufficient funds; prevent repeated confirmation and rounding exploits.

## Acceptance tests
Test exact funds, failed transaction, full inventory and buy/sell round trip. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `economy`. Owner: `economy-designer`. Related skill: [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md).

## Related patterns
- [inventory](inventory.md)
- [economy-sinks](economy-sinks.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
