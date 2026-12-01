---
id: procedural-layout
type: mechanic-pattern
category: simulation
status: reference
version: 1
route: level
---
# Seeded procedural layout

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Seed, room graph constraints, traversal metrics and content budget.

## Rule and output
Generate bounded candidates; validate connectivity and reachability; retry with cap or fallback.

## Tunable parameters
seed; room count; branching factor; retry limit. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Reject disconnected or impossible layouts; avoid infinite generation; record generator version.

## Acceptance tests
Repeat seed, test a seed corpus and verify entry-to-exit reachability. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `level`. Owner: `level-designer`. Related skill: [level-design](../../../.agents/skills/level-design/SKILL.md).

## Related patterns
- [encounter-waves](encounter-waves.md)
- [loot-table](loot-table.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
