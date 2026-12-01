---
id: evidence-deduction
type: mechanic-pattern
category: narrative
status: reference
version: 1
route: quest
---
# Evidence and deduction

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Clue IDs, known facts, candidate deductions and contradiction rules.

## Rule and output
Discover clues; record evidence; validate inference against explicit requirements without leaking solution.

## Tunable parameters
clue prerequisites; hint budget; deduction flags. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No inaccessible mandatory clue; preserve distinction between fact and hypothesis.

## Acceptance tests
Test missing evidence, false deduction, alternative route and reload. Record expected versus observed results and environment.

## Skill and delegation
Route: `quest`. Owner: `quest-designer`. Skill: [quest-design](../../../.agents/skills/quest-design/SKILL.md).

## Related patterns
- [quest-state](quest-state.md)
- [dialogue-choice](dialogue-choice.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
