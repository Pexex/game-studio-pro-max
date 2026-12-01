---
id: puzzle
type: genre-template
status: reference
version: 1
---
# Logic Puzzle

## Experience hypothesis
Comprehension, experimentation and fair recovery. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [puzzle-state](../../04-Patterns/Mechanics/puzzle-state.md)
- [tutorial-feedback](../../04-Patterns/Mechanics/tutorial-feedback.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `systems-designer`
- `ui-ux-designer`
- `accessibility-specialist`
- `playtest-analyst`
- `technical-director`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `core-loop` → systems-designer
- `ui` → ui-ux-designer
- `accessibility` → accessibility-specialist
- `playtest` → playtest-analyst
- `technical-director` → technical-director

- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [engine-selection](../../../.agents/skills/engine-selection/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Prototype one puzzle with known solution, reset and hint.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
At least one intended solution exists; reset and input alternatives work. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
