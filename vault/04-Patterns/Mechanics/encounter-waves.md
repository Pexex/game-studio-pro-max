---
id: encounter-waves
type: mechanic-pattern
category: simulation
status: reference
version: 1
route: combat
---
# Encounter waves and spawning

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Spawn points, enemy budget, active count and completion conditions.

## Rule and output
Schedule wave; validate spawn space; enforce caps; advance only on defined completion.

## Tunable parameters
wave budget; spawn interval (s); max_active. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Handle blocked spawn, unreachable enemy, despawn and player defeat.

## Acceptance tests
Test full wave, blocked location, cap and reset. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Related skill: [encounter-design](../../../.agents/skills/encounter-design/SKILL.md).

## Related patterns
- [health-damage](health-damage.md)
- [procedural-layout](procedural-layout.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
