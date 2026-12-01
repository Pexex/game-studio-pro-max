---
id: relationship
type: mechanic-pattern
category: narrative
status: reference
version: 1
route: narrative
---
# Relationship and reputation

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Actor IDs, relationship state, interaction history and thresholds.

## Rule and output
Apply bounded change for qualifying events; derive unlocked responses from state; record reason.

## Tunable parameters
score range; change/event; threshold; decay rule if any. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Prevent repeated farming unless intended; avoid equating affection with entitlement; define conflict recovery.

## Acceptance tests
Test threshold crossing, repeated event, cap and persistence. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `narrative`. Owner: `narrative-designer`. Related skill: [narrative-design](../../../.agents/skills/narrative-design/SKILL.md).

## Related patterns
- [dialogue-choice](dialogue-choice.md)
- [quest-state](quest-state.md)
- [day-night](day-night.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
