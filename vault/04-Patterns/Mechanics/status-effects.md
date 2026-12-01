---
id: status-effects
type: mechanic-pattern
category: combat
status: reference
version: 1
route: combat
---
# Timed and stacking effects

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Effect ID, source, target, duration, stacking and modifier rules.

## Rule and output
Apply or refresh effect under declared stacking policy; evaluate modifiers in stable order; remove at expiry.

## Tunable parameters
duration (s); max_stacks; tick interval (s); modifier formula. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Define immunity, cleanse, reapplication and expiry ordering; avoid infinite recursion or duplicate ticks.

## Acceptance tests
Test stacking cap, refresh, cleanse, expiry and simultaneous effects. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Related skill: [combat-design](../../../.agents/skills/combat-design/SKILL.md).

## Related patterns
- [health-damage](health-damage.md)
- [cooldown](cooldown.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
