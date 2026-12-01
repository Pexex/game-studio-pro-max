---
id: race-checkpoints
type: mechanic-pattern
category: vehicle
status: reference
version: 1
route: core-loop
---
# Race checkpoints and laps

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Ordered checkpoint IDs, participant state, lap count and time.

## Rule and output
Accept expected gate crossing once; update progress; finish when legal lap count reached.

## Tunable parameters
lap count; checkpoint order; time limit; penalty. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No shortcut lap exploit; define reverse crossings, restart and DNF.

## Acceptance tests
Test skipped gate, duplicate gate, finish and simultaneous crossing. Record expected versus observed results and environment.

## Skill and delegation
Route: `core-loop`. Owner: `systems-designer`. Skill: [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md).

## Related patterns
- [vehicle-handling](vehicle-handling.md)
- [objective-score](objective-score.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
