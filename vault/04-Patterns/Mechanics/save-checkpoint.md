---
id: save-checkpoint
type: mechanic-pattern
category: infrastructure
status: reference
version: 1
route: technical-director
---
# Save and checkpoint recovery

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Serializable state, schema version, checkpoint trigger and storage target.

## Rule and output
Capture consistent snapshot; write atomically where supported; validate version and load or recover previous snapshot.

## Tunable parameters
save schema version; checkpoint frequency; backup count. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Handle corrupt data, partial writes, migration and missing references; do not save transient invalid state.

## Acceptance tests
Round-trip representative state; simulate interrupted save and old version. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `technical-director`. Owner: `technical-director`. Related skill: [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md).

## Related patterns
- [quest-state](quest-state.md)
- [inventory](inventory.md)
- [day-night](day-night.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
