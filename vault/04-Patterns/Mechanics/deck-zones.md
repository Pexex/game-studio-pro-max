---
id: deck-zones
type: mechanic-pattern
category: cards
status: reference
version: 1
route: core-loop
---
# Deck, hand and card zones

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Unique card instance IDs, zones, shuffle seed and draw rules.

## Rule and output
Move cards between explicit zones; shuffle reproducibly; draw under hand/deck limits.

## Tunable parameters
deck size; hand cap; draw count; empty-deck policy. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Each card has exactly one zone; no duplicates without explicit token generation.

## Acceptance tests
Test empty deck, reshuffle, hand overflow and replay. Record expected versus observed results and environment.

## Skill and delegation
Route: `core-loop`. Owner: `systems-designer`. Skill: [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md).

## Related patterns
- [turn-order](turn-order.md)
- [card-costs](card-costs.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
