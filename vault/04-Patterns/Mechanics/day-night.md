---
id: day-night
type: mechanic-pattern
category: simulation
status: reference
version: 1
route: emergent
---
# Day cycle and schedule

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Game clock, schedule entries, pause/sleep policy and current day.

## Rule and output
Advance explicit game time; resolve boundary events in deterministic order; update availability.

## Tunable parameters
day length (game minutes); time scale; schedule offsets. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Handle rollover, skipped time, sleep and reload; decide whether real time matters.

## Acceptance tests
Test midnight, fast-forward across events, pause and reload. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `emergent`. Owner: `systems-designer`. Related skill: [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md).

## Related patterns
- [gathering](gathering.md)
- [relationship](relationship.md)
- [shop](shop.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
