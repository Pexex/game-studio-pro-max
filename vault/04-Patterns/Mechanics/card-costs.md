---
id: card-costs
type: mechanic-pattern
category: cards
status: reference
version: 1
route: balance
---
# Card costs and legal plays

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Card instance, resource pool, legal targets and turn state.

## Rule and output
Validate cost and targets; debit resource atomically; move card to resolution zone.

## Tunable parameters
resource types; cost; per-turn recovery. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No payment for rejected play; define alternate costs and refunds.

## Acceptance tests
Test exact cost, invalid target, repeat click and cancellation. Record expected versus observed results and environment.

## Skill and delegation
Route: `balance`. Owner: `systems-designer`. Skill: [balance-math](../../../.agents/skills/balance-math/SKILL.md).

## Related patterns
- [deck-zones](deck-zones.md)
- [action-points](action-points.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
