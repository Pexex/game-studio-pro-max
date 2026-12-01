---
id: effect-resolution
type: mechanic-pattern
category: cards
status: reference
version: 1
route: emergent
---
# Effect queue and resolution

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Effect queue/stack, event IDs, priorities and target validity.

## Rule and output
Resolve effects in specified order; revalidate targets; enqueue triggered effects under bounded rules.

## Tunable parameters
priority policy; recursion cap; trigger limits. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No infinite trigger loop or double execution; define simultaneous effects.

## Acceptance tests
Test nested triggers, invalid target, priority and recursion cap. Record expected versus observed results and environment.

## Skill and delegation
Route: `emergent`. Owner: `systems-designer`. Skill: [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md).

## Related patterns
- [deck-zones](deck-zones.md)
- [status-effects](status-effects.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
