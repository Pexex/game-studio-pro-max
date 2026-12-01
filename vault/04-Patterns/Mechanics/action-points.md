---
id: action-points
type: mechanic-pattern
category: tactics
status: reference
version: 1
route: balance
---
# Action point budget

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Turn owner, available points and action costs.

## Rule and output
Validate and debit a legal action atomically; restore points at defined turn boundary.

## Tunable parameters
points/turn; action cost; carryover cap. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Reject overspending and double execution; define refunded actions.

## Acceptance tests
Test exact cost, cancellation and turn reset. Record expected versus observed results and environment.

## Skill and delegation
Route: `balance`. Owner: `systems-designer`. Skill: [balance-math](../../../.agents/skills/balance-math/SKILL.md).

## Related patterns
- [turn-order](turn-order.md)
- [grid-movement](grid-movement.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
