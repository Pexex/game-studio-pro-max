---
id: vehicle-handling
type: mechanic-pattern
category: vehicle
status: reference
version: 1
route: 3d
---
# Vehicle handling

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Vehicle state, steering, throttle, brake, surface and traction.

## Rule and output
Apply bounded acceleration and steering model per step; resolve grip and collision.

## Tunable parameters
acceleration; brake; steering angle; grip curve. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Define reverse, airborne and recovery behavior; no frame-dependent control.

## Acceptance tests
Compare braking distance, turning radius and repeatability. Record expected versus observed results and environment.

## Skill and delegation
Route: `3d`. Owner: `gameplay-programmer`. Skill: [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md).

## Related patterns
- [collision-response](collision-response.md)
- [race-checkpoints](race-checkpoints.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
