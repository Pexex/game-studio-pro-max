---
id: alarm-investigation
type: mechanic-pattern
category: stealth
status: reference
version: 1
route: combat
---
# Alarm and investigation

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Reported location, evidence age, alert level and search agents.

## Rule and output
Share only authorized knowledge; investigate last known location; clear or escalate on new evidence.

## Tunable parameters
search radius; alert duration; communication range. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Prevent endless search and unjustified exact tracking.

## Acceptance tests
Test false alarm, lost target, multiple reports and return to patrol. Record expected versus observed results and environment.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Skill: [encounter-design](../../../.agents/skills/encounter-design/SKILL.md).

## Related patterns
- [stealth-detection](stealth-detection.md)
- [enemy-ai](enemy-ai.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
