---
id: target-lock
type: mechanic-pattern
category: combat
status: reference
version: 1
route: 3d
---
# Target lock and switching

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Candidate targets, camera/frustum, occlusion and player input.

## Rule and output
Rank eligible targets; maintain stable lock until invalid; switch on directional request.

## Tunable parameters
range; angle; switch threshold; hysteresis. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Release destroyed or invalid targets; avoid rapid oscillation.

## Acceptance tests
Test two close targets, occlusion, death and manual unlock. Record expected versus observed results and environment.

## Skill and delegation
Route: `3d`. Owner: `gameplay-programmer`. Skill: [game-feel](../../../.agents/skills/game-feel/SKILL.md).

## Related patterns
- [camera-follow](camera-follow.md)
- [enemy-ai](enemy-ai.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
