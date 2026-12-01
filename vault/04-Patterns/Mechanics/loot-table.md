---
id: loot-table
type: mechanic-pattern
category: economy
status: reference
version: 1
route: loot
---
# Weighted loot and pity

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Eligible entries, positive weights, RNG seed and optional pity state.

## Rule and output
Filter eligible entries; normalize weights; sample reproducibly; update pity only under documented rules.

## Tunable parameters
weights; rolls; guaranteed threshold; rarity tiers. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Define empty tables, invalid weights, duplicates, pity reset and reward transaction.

## Acceptance tests
Verify fixed-seed reproducibility, zero eligible entries, frequencies with uncertainty and pity bound. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `loot`. Owner: `economy-designer`. Related skill: [loot-design](../../../.agents/skills/loot-design/SKILL.md).

## Related patterns
- [inventory](inventory.md)
- [progression](progression.md)
- [economy-sinks](economy-sinks.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
