---
id: cooldown
type: mechanic-pattern
category: combat
status: reference
version: 1
route: combat
---
# Cooldown and ability readiness

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Ability state, clock, input event and action eligibility.

## Rule and output
On accepted action set ready time; reject or buffer premature input according to explicit policy; publish remaining time.

## Tunable parameters
duration (s); buffer window (s); time source. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Specify pause, reset, cancellation and save/load behavior; no cooldown for rejected action unless designed.

## Acceptance tests
Test boundary just before/at ready time and pause/resume. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `combat`. Owner: `combat-designer`. Related skill: [combat-design](../../../.agents/skills/combat-design/SKILL.md).

## Related patterns
- [aim-and-charge](aim-and-charge.md)
- [stamina](stamina.md)
- [status-effects](status-effects.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
