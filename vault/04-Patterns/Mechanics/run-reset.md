---
id: run-reset
type: mechanic-pattern
category: progression
status: reference
version: 1
route: progression
---
# Run reset and meta progression

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Run state, permanent state, seed and eligible reward events.

## Rule and output
On terminal run, commit authorized meta rewards once; reset run-only fields and generate next seed.

## Tunable parameters
persistent fields; reward conversion; seed policy. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No unintentional carryover or double rewards after crash/reload.

## Acceptance tests
Test defeat, victory, interrupted commit and next-run initialization. Record expected versus observed results and environment.

## Skill and delegation
Route: `progression`. Owner: `systems-designer`. Skill: [progression-design](../../../.agents/skills/progression-design/SKILL.md).

## Related patterns
- [procedural-layout](procedural-layout.md)
- [progression](progression.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
