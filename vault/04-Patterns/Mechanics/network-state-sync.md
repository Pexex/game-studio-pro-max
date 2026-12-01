---
id: network-state-sync
type: mechanic-pattern
category: multiplayer
status: reference
version: 1
route: multiplayer
---
# Authoritative state synchronization

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Server tick, client inputs, sequence IDs, snapshots and connection state.

## Rule and output
Validate inputs at authority; reconcile predicted state from versioned snapshots; interpolate remote actors.

## Tunable parameters
tick rate; snapshot rate; prediction window; timeout. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Do not trust client score or inventory; reject replay and stale input.

## Acceptance tests
Test latency, loss, reordered packets, reconnection and invalid input. Record expected versus observed results and environment.

## Skill and delegation
Route: `multiplayer`. Owner: `software-architect`. Skill: [multiplayer-systems](../../../.agents/skills/multiplayer-systems/SKILL.md).

## Related patterns
- [movement](movement.md)
- [objective-score](objective-score.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
