---
id: progression
type: mechanic-pattern
category: progression
status: reference
version: 1
route: progression
---
# Experience and milestone unlocks

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Current progress, eligible milestones, reward IDs and prerequisites.

## Rule and output
Accumulate progress from valid events; evaluate prerequisites; grant each unlock once; expose next goal.

## Tunable parameters
thresholds; progress/event; milestone prerequisites. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
No circular dependency; define overflow and migration when thresholds change.

## Acceptance tests
Test multiple thresholds in one event, repeated reward, save/load and slow path. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `progression`. Owner: `systems-designer`. Related skill: [progression-design](../../../.agents/skills/progression-design/SKILL.md).

## Related patterns
- [loot-table](loot-table.md)
- [quest-state](quest-state.md)
- [economy-sinks](economy-sinks.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
