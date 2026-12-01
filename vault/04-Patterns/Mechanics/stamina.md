---
id: stamina
type: mechanic-pattern
category: combat
status: reference
version: 1
route: combat
---
# Stamina and recovery

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Current resource, action cost, regeneration rate and state.

## Rule and output
Require sufficient stamina; debit once; regenerate after defined delay; clamp to capacity.

## Tunable parameters
capacity; cost/action; recovery units/s; delay (s). Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Handle zero resource, simultaneous actions and interrupted regeneration; avoid irreversible exhaustion.

## Acceptance tests
Test depletion, failed action, recovery cap and identical fixed-duration sequences. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Related skill: [balance-math](../../../.agents/skills/balance-math/SKILL.md).

## Related patterns
- [movement](movement.md)
- [cooldown](cooldown.md)
- [health-damage](health-damage.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
