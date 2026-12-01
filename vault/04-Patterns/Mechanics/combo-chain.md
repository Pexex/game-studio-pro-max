---
id: combo-chain
type: mechanic-pattern
category: combat
status: reference
version: 1
route: combat
---
# Combo chains

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Current attack, buffered input, cancel window and target state.

## Rule and output
Advance along legal combo transitions; expire buffer; reset on interruption or chain termination.

## Tunable parameters
buffer duration; chain window; cancel rules; damage scaling. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No infinite chain without deliberate rule; preserve animation and hit timing.

## Acceptance tests
Test missed link, cancel, interruption and repeated input. Record expected versus observed results and environment.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Skill: [combat-design](../../../.agents/skills/combat-design/SKILL.md).

## Related patterns
- [cooldown](cooldown.md)
- [health-damage](health-damage.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
