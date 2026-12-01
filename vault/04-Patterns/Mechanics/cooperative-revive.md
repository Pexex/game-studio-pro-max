---
id: cooperative-revive
type: mechanic-pattern
category: multiplayer
status: reference
version: 1
route: multiplayer
---
# Cooperative revive

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Downed player, eligible rescuer, timer, distance and authoritative state.

## Rule and output
Start bounded revive interaction; cancel on invalid conditions; commit recovery once.

## Tunable parameters
revive duration; range; downed timer; restored HP. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Server resolves simultaneous attempts; define disconnect and damage interruption.

## Acceptance tests
Test simultaneous revive, disconnect, timeout and cancel. Record expected versus observed results and environment.

## Skill and delegation
Route: `multiplayer`. Owner: `software-architect`. Skill: [multiplayer-systems](../../../.agents/skills/multiplayer-systems/SKILL.md).

## Related patterns
- [health-damage](health-damage.md)
- [objective-score](objective-score.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
