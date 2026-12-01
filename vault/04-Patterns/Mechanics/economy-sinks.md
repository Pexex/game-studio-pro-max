---
id: economy-sinks
type: mechanic-pattern
category: economy
status: reference
version: 1
route: economy
---
# Resource sources and sinks

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Resource ledger, starting balance, sources, sinks, caps and time scale.

## Rule and output
Record flows with explicit units; model scenarios; compare net accumulation and time-to-goal.

## Tunable parameters
income/time; cost/action; cap; conversion ratio. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Avoid negative resources or unbounded minting unless intentional; distinguish simulated and measured rates.

## Acceptance tests
Check ledger conservation, zero income, caps and sensitivity. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `economy`. Owner: `economy-designer`. Related skill: [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md).

## Related patterns
- [shop](shop.md)
- [crafting](crafting.md)
- [progression](progression.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
