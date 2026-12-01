---
id: health-damage
type: mechanic-pattern
category: combat
status: reference
version: 1
route: combat
---
# Health and damage

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Health, damage event ID, mitigation and target validity.

## Rule and output
Validate hit, compute mitigated damage, clamp health and emit a single defeat transition at zero.

## Tunable parameters
max_hp; damage (hp/event); mitigation rule; invulnerability duration (s). Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Prevent negative HP and duplicate event effects; define healing, overkill and friendly-fire policy.

## Acceptance tests
Test zero/maximum damage, repeated event IDs, simultaneous hits and healing at cap. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Related skill: [combat-design](../../../.agents/skills/combat-design/SKILL.md).

## Related patterns
- [cooldown](cooldown.md)
- [stamina](stamina.md)
- [status-effects](status-effects.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
