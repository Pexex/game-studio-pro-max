---
id: enemy-ai
type: mechanic-pattern
category: combat
status: reference
version: 1
route: combat
---
# Enemy state machine

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Perception, current goal, state, reachable actions and navigation.

## Rule and output
Evaluate ordered guards; transition among patrol, pursue, attack, recover and retreat; use bounded decision ticks.

## Tunable parameters
decision interval; aggression; detection range; cooldown. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No attack during invalid recovery; handle unreachable targets and despawn.

## Acceptance tests
Test each transition, unreachable target and simultaneous guards. Record expected versus observed results and environment.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Skill: [combat-design](../../../.agents/skills/combat-design/SKILL.md).

## Related patterns
- [health-damage](health-damage.md)
- [encounter-waves](encounter-waves.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
