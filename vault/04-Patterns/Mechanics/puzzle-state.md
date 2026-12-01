---
id: puzzle-state
type: mechanic-pattern
category: puzzle
status: reference
version: 1
route: core-loop
---
# Puzzle state and reset

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Puzzle state, legal actions, solved predicate and reset snapshot.

## Rule and output
Apply legal transition; check solved condition; preserve undo/reset where intended.

## Tunable parameters
move budget; hints; reset policy. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No accidental irrecoverable state unless explicit; define multiple solutions.

## Acceptance tests
Test known solution, invalid move, undo/reset and reload. Record expected versus observed results and environment.

## Skill and delegation
Route: `core-loop`. Owner: `systems-designer`. Skill: [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md).

## Related patterns
- [objective-score](objective-score.md)
- [save-checkpoint](save-checkpoint.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
