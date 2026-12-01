---
id: gathering
type: mechanic-pattern
category: economy
status: reference
version: 1
route: economy
---
# Gathering and resource nodes

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Node state, available resource, tool eligibility and time.

## Rule and output
Validate interaction; reduce node stock; grant resource; schedule regeneration if renewable.

## Tunable parameters
yield; stock; respawn time (game time); action cost. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Define depleted behavior, inventory overflow and offline time policy.

## Acceptance tests
Test last unit, repeat interaction, full inventory and respawn. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `economy`. Owner: `economy-designer`. Related skill: [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md).

## Related patterns
- [inventory](inventory.md)
- [crafting](crafting.md)
- [day-night](day-night.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
