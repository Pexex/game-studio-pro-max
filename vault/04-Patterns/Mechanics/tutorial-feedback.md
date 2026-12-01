---
id: tutorial-feedback
type: mechanic-pattern
category: experience
status: reference
version: 1
route: ui
---
# Tutorial and contextual feedback

Engine-neutral reference pattern; adapt to the approved project. Not tested implementation or balanced default.

## Inputs and state
Player state, observed actions, trigger conditions and input mode.

## Rule and output
Show relevant cue only when needed; allow skip/revisit; confirm action with accessible feedback; suppress completed prompts.

## Tunable parameters
trigger delay (s); repeat limit; completion predicate. Choose values from project requirements and playtests; units are illustrative.

## Edge cases and invariants
Avoid modal deadlocks and inaccessible cues; support remapping and non-color alternatives.

## Acceptance tests
Test first-run, experienced skip, incorrect action and alternate input. Record actual environment, expected/observed result and remaining uncertainty.

## Skill and delegation
Route: `ui`. Owner: `ui-ux-designer`. Related skill: [game-ux](../../../.agents/skills/game-ux/SKILL.md).

## Related patterns
- [movement](movement.md)
- [aim-and-charge](aim-and-charge.md)
- [progression](progression.md)

## Adoption
Copy only this pattern and needed related patterns into the private project's notes. Record chosen parameters, dependencies and approved deviations in the GDD; do not treat this reference as an approved decision.
