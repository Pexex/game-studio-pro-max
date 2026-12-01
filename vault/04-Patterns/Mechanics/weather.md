---
id: weather
type: mechanic-pattern
category: life-sim
status: reference
version: 1
route: emergent
---
# Weather and seasonal states

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
World clock, season, weather state and transition rules.

## Rule and output
Select eligible weather state via schedule or seeded transition; publish effects.

## Tunable parameters
season duration; transition weights; effect modifiers. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Avoid impossible weather combos; define persistence and skipped time.

## Acceptance tests
Test season boundary, deterministic seed, save/load and effect expiry. Record expected versus observed results and environment.

## Skill and delegation
Route: `emergent`. Owner: `systems-designer`. Skill: [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md).

## Related patterns
- [day-night](day-night.md)
- [crop-growth](crop-growth.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
