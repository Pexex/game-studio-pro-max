---
id: construction
type: mechanic-pattern
category: building
status: reference
version: 1
route: economy
---
# Grid or freeform construction

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Blueprint, placement preview, footprint, resource ledger and constraints.

## Rule and output
Validate placement and funds; reserve footprint; commit construction and cost once.

## Tunable parameters
footprint; construction time; resource cost; rotation. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Invalid placement does not debit resources; demolition refund policy explicit.

## Acceptance tests
Test overlap, unsupported placement, insufficient funds and reload. Record expected versus observed results and environment.

## Skill and delegation
Route: `economy`. Owner: `economy-designer`. Skill: [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md).

## Related patterns
- [inventory](inventory.md)
- [production-chain](production-chain.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
