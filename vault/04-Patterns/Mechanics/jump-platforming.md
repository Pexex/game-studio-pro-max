---
id: jump-platforming
type: mechanic-pattern
category: traversal
status: reference
version: 1
route: 2d
---
# Jump and platforming

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Ground contact, vertical velocity, input timestamps and moving surface state.

## Rule and output
Apply jump impulse on eligible press; buffer a recent press and optionally allow a short grace window after leaving ground.

## Tunable parameters
jump impulse; gravity; coyote time; buffer duration. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
No repeated airborne jump unless granted; resolve moving platform velocity consistently.

## Acceptance tests
Compare apex, landing and buffered/grace input at different frame rates. Record expected versus observed results and environment.

## Skill and delegation
Route: `2d`. Owner: `gameplay-programmer`. Skill: [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md).

## Related patterns
- [movement](movement.md)
- [collision-response](collision-response.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
