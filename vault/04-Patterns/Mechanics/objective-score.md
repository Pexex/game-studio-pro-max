---
id: objective-score
type: mechanic-pattern
category: simulation
status: reference
version: 1
route: core-loop
---
# Score and round objectives

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Round state, scoring events, legal participants and win conditions.

## Rule and output
Validate event ID and state; update score once; evaluate win/tie condition; transition round.

## Tunable parameters
points/event; target score; time limit (s); tie rule. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
No score after round end; define simultaneous events, restart and disconnection.

## Acceptance tests
Test boundary score, duplicate events, tie and reset. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `core-loop`. Owner: `systems-designer`. Related skill: [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md).

## Related patterns
- [aim-and-charge](aim-and-charge.md)
- [collision-response](collision-response.md)
- [progression](progression.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
