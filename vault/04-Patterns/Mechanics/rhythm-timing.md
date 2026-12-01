---
id: rhythm-timing
type: mechanic-pattern
category: rhythm
status: reference
version: 1
route: core-loop
---
# Rhythm timing judgment

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Audio clock, note timestamps, input timestamps and calibration offset.

## Rule and output
Compare input to nearest eligible note; assign timing grade once; update score.

## Tunable parameters
timing windows (ms); calibration; miss deadline. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Use one authoritative clock; no double judgment; offer accessible calibration.

## Acceptance tests
Test early/late boundaries, latency compensation, pause and seek. Record expected versus observed results and environment.

## Skill and delegation
Route: `core-loop`. Owner: `systems-designer`. Skill: [game-feel](../../../.agents/skills/game-feel/SKILL.md).

## Related patterns
- [objective-score](objective-score.md)
- [tutorial-feedback](tutorial-feedback.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
