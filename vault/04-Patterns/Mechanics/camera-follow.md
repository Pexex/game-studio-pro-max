---
id: camera-follow
type: mechanic-pattern
category: control
status: reference
version: 1
route: 3d
---
# Camera follow

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Target transform, level bounds, camera mode and obstacle policy.

## Rule and output
Track target with bounded smoothing; clamp to level or avoid obstructions; apply user settings.

## Tunable parameters
follow_distance (units); damping (s); lookahead (units). Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Teleport resets smoothing; avoid oscillation and motion sickness; camera cannot reveal forbidden space.

## Acceptance tests
Test sudden direction changes, wall proximity and reduced-motion settings. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `3d`. Owner: `gameplay-programmer`. Related skill: [game-feel](../../../.agents/skills/game-feel/SKILL.md).

## Related patterns
- [movement](movement.md)
- [collision-response](collision-response.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
