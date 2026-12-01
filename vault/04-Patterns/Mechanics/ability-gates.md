---
id: ability-gates
type: mechanic-pattern
category: traversal
status: reference
version: 1
route: level
---
# Ability-gated exploration

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Map graph, unlocked abilities and gate requirements.

## Rule and output
Permit traversal only if a gate predicate passes; expose readable hints and track reachable regions.

## Tunable parameters
gate requirements; ability IDs; shortcut policy. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No required region becomes permanently inaccessible through ordinary progression.

## Acceptance tests
Run reachability before and after each unlock; test return route. Record expected versus observed results and environment.

## Skill and delegation
Route: `level`. Owner: `level-designer`. Skill: [level-design](../../../.agents/skills/level-design/SKILL.md).

## Related patterns
- [progression](progression.md)
- [jump-platforming](jump-platforming.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
