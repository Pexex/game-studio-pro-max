---
id: power-network
type: mechanic-pattern
category: building
status: reference
version: 1
route: emergent
---
# Power or utility networks

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Network graph, supply, demand, capacity and priorities.

## Rule and output
Compute connected components; allocate supply by documented policy; signal shortages.

## Tunable parameters
generation; demand; storage; priority. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No energy creation; define disconnect and overload behavior.

## Acceptance tests
Test split network, zero supply, overload and recovery. Record expected versus observed results and environment.

## Skill and delegation
Route: `emergent`. Owner: `systems-designer`. Skill: [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md).

## Related patterns
- [construction](construction.md)
- [production-chain](production-chain.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
