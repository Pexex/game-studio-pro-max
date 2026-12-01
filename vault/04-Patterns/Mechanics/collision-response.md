---
id: collision-response
type: mechanic-pattern
category: control
status: reference
version: 1
route: 3d
---
# Collision and impact response

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Shapes, velocities, collision layers and material properties.

## Rule and output
Resolve contacts using engine physics; distinguish trigger from solid; emit impact once per intended event.

## Tunable parameters
restitution (0–1 for passive bounce); friction; fixed_step (s). Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Fast bodies can tunnel; handle initial overlap and repeated contacts; avoid duplicate hit events.

## Acceptance tests
Test high-speed collision, resting contact, repeated bounce and frame-rate variation. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `3d`. Owner: `gameplay-programmer`. Related skill: [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md).

## Related patterns
- [movement](movement.md)
- [aim-and-charge](aim-and-charge.md)
- [health-damage](health-damage.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
