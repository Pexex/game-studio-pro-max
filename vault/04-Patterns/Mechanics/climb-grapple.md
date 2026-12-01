---
id: climb-grapple
type: mechanic-pattern
category: traversal
status: reference
version: 1
route: 3d
---
# Climbing and grappling

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Anchor validity, attachment state, reach and player velocity.

## Rule and output
Select reachable anchor; attach with explicit constraint; release preserving intended momentum.

## Tunable parameters
reach; rope length; pull speed; detach impulse. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Handle destroyed anchors, obstruction and unavailable ledges.

## Acceptance tests
Test unreachable target, release, obstacle contact and reset. Record expected versus observed results and environment.

## Skill and delegation
Route: `3d`. Owner: `gameplay-programmer`. Skill: [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md).

## Related patterns
- [movement](movement.md)
- [collision-response](collision-response.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
