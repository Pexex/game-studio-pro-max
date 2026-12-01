---
id: turn-order
type: mechanic-pattern
category: tactics
status: reference
version: 1
route: balance
---
# Turn and initiative order

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Participants, initiative, turn state and pending effects.

## Rule and output
Sort with stable tie rule; consume turn; process start/end effects in documented order.

## Tunable parameters
initiative formula; turn limit; tie rule. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No duplicate or skipped turns; handle eliminated and newly spawned actors.

## Acceptance tests
Test ties, removal, skip and end-of-round effects. Record expected versus observed results and environment.

## Skill and delegation
Route: `balance`. Owner: `systems-designer`. Skill: [balance-math](../../../.agents/skills/balance-math/SKILL.md).

## Related patterns
- [action-points](action-points.md)
- [status-effects](status-effects.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
