---
id: production-chain
type: mechanic-pattern
category: building
status: reference
version: 1
route: economy
---
# Production chains

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Recipes, machine buffers, input/output rates and routing.

## Rule and output
Consume inputs only when capacity is available; produce outputs at defined ticks.

## Tunable parameters
throughput; buffer cap; batch size; power demand. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No resource duplication; backpressure stops or redirects production.

## Acceptance tests
Test full output, missing input, bottleneck and conservation. Record expected versus observed results and environment.

## Skill and delegation
Route: `economy`. Owner: `economy-designer`. Skill: [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md).

## Related patterns
- [crafting](crafting.md)
- [path-routing](path-routing.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
