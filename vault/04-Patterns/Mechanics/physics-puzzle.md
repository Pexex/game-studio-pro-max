---
id: physics-puzzle
type: mechanic-pattern
category: puzzle
status: reference
version: 1
route: 3d
---
# Physics puzzle constraints

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Objects, constraints, forces, goal sensors and reset state.

## Rule and output
Resolve manipulation and physics under fixed settings; evaluate stable goal condition.

## Tunable parameters
mass; friction; force limits; hold duration. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Avoid one-frame false completion and irreversible accidental states.

## Acceptance tests
Test reset, known solution, collision edge and stable goal. Record expected versus observed results and environment.

## Skill and delegation
Route: `3d`. Owner: `gameplay-programmer`. Skill: [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md).

## Related patterns
- [collision-response](collision-response.md)
- [puzzle-state](puzzle-state.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
