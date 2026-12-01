---
id: crafting
type: mechanic-pattern
category: economy
status: reference
version: 1
route: economy
---
# Recipe crafting

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Recipe, inputs, outputs, station, inventory and unlock state.

## Rule and output
Verify prerequisites and output capacity; consume inputs and grant output in one transaction.

## Tunable parameters
ingredient quantities; output count; craft time (s). Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Reject missing materials; avoid duplication on cancel/reload; define whether timed jobs reserve inputs.

## Acceptance tests
Test insufficient material, full inventory, cancellation and repeated completion. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `economy`. Owner: `economy-designer`. Related skill: [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md).

## Related patterns
- [inventory](inventory.md)
- [gathering](gathering.md)
- [progression](progression.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
