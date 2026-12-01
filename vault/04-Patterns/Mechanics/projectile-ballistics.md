---
id: projectile-ballistics
type: mechanic-pattern
category: combat
status: reference
version: 1
route: 3d
---
# Projectile ballistics

Engine-neutral reference; not an implemented or playtested mechanic.

## Inputs and state
Origin, velocity, gravity, collision layers and lifetime.

## Rule and output
Integrate or analytically evaluate trajectory; sweep collision; resolve first valid hit and expire.

## Tunable parameters
speed; gravity; radius; lifetime; drag model. Choose actual values, units and ranges from project requirements and experiments.

## Invariants and edge cases
Avoid tunneling and multiple unintended hits; specify units and time step.

## Acceptance tests
Verify known trajectory, fast collision and lifetime expiry. Record expected versus observed results and environment.

## Skill and delegation
Route: `3d`. Owner: `gameplay-programmer`. Skill: [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md).

## Related patterns
- [collision-response](collision-response.md)
- [aim-and-charge](aim-and-charge.md)

## Adoption
Confirm experience pillar, state ownership, input accessibility, dependencies, and chosen parameters. Independent QA and producer approval are required for material changes.
