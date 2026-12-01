---
id: team-objectives
type: mechanic-pattern
category: multiplayer
status: reference
version: 1
route: core-loop
---
# Team objectives and scoring

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Team membership, objective state, contesting actors and score events.

## Rule and output
Resolve objective progress under declared contest rules; credit valid team once.

## Tunable parameters
capture duration; scoring rate; contest policy. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Define ties, team switching, disconnect and round reset.

## Acceptance tests
Test contest, simultaneous capture, disconnect and repeated event. Record expected versus observed results and environment.

## Skill and delegation
Route: `core-loop`. Owner: `systems-designer`. Skill: [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md).

## Related patterns
- [objective-score](objective-score.md)
- [network-state-sync](network-state-sync.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
