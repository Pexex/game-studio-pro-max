---
id: fear-pressure
type: mechanic-pattern
category: horror
status: reference
version: 1
route: player-psychology
---
# Fear and tension pacing

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Threat visibility, safe zones, recent pressure and accessibility settings.

## Rule and output
Alternate anticipation, pressure and relief through transparent design cues; avoid forced physiological claims.

## Tunable parameters
threat cadence; relief duration; intensity options. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Respect reduced motion/audio and opt-outs; no coercive player profiling.

## Acceptance tests
Test pacing sequence, safe recovery and accessibility alternatives. Record expected versus observed results and environment.

## Skill and delegation
Route: `player-psychology`. Owner: `player-psychology-specialist`. Skill: [player-psychology](../../../.agents/skills/player-psychology/SKILL.md).

## Related patterns
- [enemy-ai](enemy-ai.md)
- [stealth-detection](stealth-detection.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
