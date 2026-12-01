---
id: deck-construction
type: mechanic-pattern
category: cards
status: reference
version: 1
route: progression
---
# Deck construction and drafting

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Card pool, ownership, format restrictions and current selections.

## Rule and output
Validate deck size/copies/eligibility; draft choices from seeded pool; commit only legal configuration.

## Tunable parameters
deck limits; copies; pack size; draft rounds. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No illegal card or duplicate pick; distinguish collection from deck references.

## Acceptance tests
Test boundary deck size, duplicate limit, incomplete draft and import. Record expected versus observed results and environment.

## Skill and delegation
Route: `progression`. Owner: `systems-designer`. Skill: [progression-design](../../../.agents/skills/progression-design/SKILL.md).

## Related patterns
- [deck-zones](deck-zones.md)
- [loot-table](loot-table.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
