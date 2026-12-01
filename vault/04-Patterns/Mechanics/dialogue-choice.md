---
id: dialogue-choice
type: mechanic-pattern
category: narrative
status: reference
version: 1
route: narrative
---
# Branching dialogue and consequences

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Dialogue nodes, options, condition flags and world state.

## Rule and output
Present eligible choices; commit selected option once; record consequences; transition to valid next node.

## Tunable parameters
flag types; choice conditions; repeat policy. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Provide fallback if no option qualifies; check inaccessible branches and character continuity.

## Acceptance tests
Traverse each reachable choice, repeat interaction and reload at branch. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `narrative`. Owner: `narrative-designer`. Related skill: [narrative-design](../../../.agents/skills/narrative-design/SKILL.md).

## Related patterns
- [quest-state](quest-state.md)
- [relationship](relationship.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
