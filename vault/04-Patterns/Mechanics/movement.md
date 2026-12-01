---
id: movement
type: mechanic-pattern
category: control
status: reference
version: 1
route: 2d
---
# Movement and acceleration

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Player input vector, speed cap, acceleration and collision.

## Rule and output
Convert input to desired velocity; accelerate toward it per simulation step; resolve collision and publish actual displacement.

## Tunable parameters
max_speed (world units/s); acceleration (units/s²); deadzone (0–1). Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
No input decelerates; normalize diagonal input if equal speed is intended; avoid wall penetration.

## Acceptance tests
Compare axial/diagonal travel and two frame rates; release input and verify stopping distance. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `2d`. Owner: `gameplay-programmer`. Related skill: [game-feel](../../../.agents/skills/game-feel/SKILL.md).

## Related patterns
- [camera-follow](camera-follow.md)
- [stamina](stamina.md)
- [collision-response](collision-response.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
