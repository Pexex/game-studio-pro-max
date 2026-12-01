---
id: fishing
type: mechanic-pattern
category: life-sim
status: reference
version: 1
route: core-loop
---
# Fishing bite and reel

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Cast location, eligible fish, RNG state and reel inputs.

## Rule and output
Sample bite delay and eligible catch; run readable reel challenge; award outcome once.

## Tunable parameters
bite range; tension limit; catch weights; difficulty. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Define cancel and missed bite; no duplicate reward or inaccessible precision requirement.

## Acceptance tests
Test no bite, line break, success, repeat seed and alternative controls. Record expected versus observed results and environment.

## Skill and delegation
Route: `core-loop`. Owner: `systems-designer`. Skill: [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md).

## Related patterns
- [loot-table](loot-table.md)
- [inventory](inventory.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
