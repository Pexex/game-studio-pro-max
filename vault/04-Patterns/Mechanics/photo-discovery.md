---
id: photo-discovery
type: mechanic-pattern
category: experience
status: reference
version: 1
route: core-loop
---
# Photography and discovery

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Camera pose, target visibility, discovery tags and collection state.

## Rule and output
Evaluate framing/visibility against explicit criteria; record valid discovery once.

## Tunable parameters
distance; framing tolerance; discovery reward. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No repeated reward unless intended; avoid inaccessible precision requirements.

## Acceptance tests
Test occluded target, duplicate photo, alternate controls and discovery save. Record expected versus observed results and environment.

## Skill and delegation
Route: `core-loop`. Owner: `systems-designer`. Skill: [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md).

## Related patterns
- [camera-follow](camera-follow.md)
- [progression](progression.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
