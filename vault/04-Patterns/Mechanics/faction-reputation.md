---
id: faction-reputation
type: mechanic-pattern
category: narrative
status: reference
version: 1
route: narrative
---
# Faction reputation

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Faction scores, event source, alliances and reputation thresholds.

## Rule and output
Apply bounded changes and publish faction responses under explicit relationship rules.

## Tunable parameters
score range; event delta; hostility thresholds. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Avoid unexplained global knowledge; define conflicting faction effects.

## Acceptance tests
Test opposing factions, threshold, repeated event and persistence. Record expected versus observed results and environment.

## Skill and delegation
Route: `narrative`. Owner: `narrative-designer`. Skill: [narrative-design](../../../.agents/skills/narrative-design/SKILL.md).

## Related patterns
- [relationship](relationship.md)
- [quest-state](quest-state.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
