---
id: path-routing
type: mechanic-pattern
category: simulation
status: reference
version: 1
route: emergent
---
# Path routing and reservations

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Navigation graph, moving agents, destinations and capacity.

## Rule and output
Compute bounded routes; reserve contested resources or replan after timeout.

## Tunable parameters
cost function; queue capacity; replan interval. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Prevent starvation, infinite replan loops and deadlocked reservations.

## Acceptance tests
Test opposing traffic, blocked edge and destination removal. Record expected versus observed results and environment.

## Skill and delegation
Route: `emergent`. Owner: `systems-designer`. Skill: [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md).

## Related patterns
- [unit-commands](unit-commands.md)
- [production-chain](production-chain.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
