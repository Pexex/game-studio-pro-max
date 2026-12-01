---
id: aim-and-charge
type: mechanic-pattern
category: control
status: reference
version: 1
route: 3d
---
# Aim and charged action

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Aim direction, press/release events, legal action state and resource.

## Rule and output
Start charge on valid press; map bounded duration to action strength; commit once on release; reset on cancellation.

## Tunable parameters
charge_time (s); min/max strength; aim cone (degrees). Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Held input cannot exceed cap; cancel on invalid state; alternative input if precision or hold is a barrier.

## Acceptance tests
Test tap, full charge, overhold, interrupted charge and deterministic release. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `3d`. Owner: `gameplay-programmer`. Related skill: [game-feel](../../../.agents/skills/game-feel/SKILL.md).

## Related patterns
- [collision-response](collision-response.md)
- [cooldown](cooldown.md)
- [stamina](stamina.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
