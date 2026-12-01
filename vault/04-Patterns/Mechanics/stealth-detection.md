---
id: stealth-detection
type: mechanic-pattern
category: stealth
status: reference
version: 1
route: combat
---
# Stealth detection

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Observer vision/hearing, occlusion, suspicion and target motion.

## Rule and output
Accumulate evidence from visible/audible events; transition unaware→suspicious→alert and decay after loss.

## Tunable parameters
view cone; range; sound radius; suspicion thresholds. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Define hidden/occluded behavior and distinguish detection from omniscient knowledge.

## Acceptance tests
Test behind wall, edge of cone, noise, decay and two observers. Record expected versus observed results and environment.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Skill: [encounter-design](../../../.agents/skills/encounter-design/SKILL.md).

## Related patterns
- [enemy-ai](enemy-ai.md)
- [alarm-investigation](alarm-investigation.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
