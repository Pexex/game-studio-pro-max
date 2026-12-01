---
id: quest-state
type: mechanic-pattern
category: narrative
status: reference
version: 1
route: quest
---
# Quest state machine

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Quest ID, prerequisites, objectives, event IDs and persistence.

## Rule and output
Transition between explicit available/active/completed/failed states under guards; grant terminal reward once.

## Tunable parameters
objective counts; retry policy; prerequisite IDs. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Define abandon, early item pickup, missing target and duplicate completion.

## Acceptance tests
Test normal path, branch, abandon/retry, out-of-order event and reload. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `quest`. Owner: `quest-designer`. Related skill: [quest-design](../../../.agents/skills/quest-design/SKILL.md).

## Related patterns
- [dialogue-choice](dialogue-choice.md)
- [progression](progression.md)
- [inventory](inventory.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
