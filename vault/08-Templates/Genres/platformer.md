---
id: platformer
type: genre-template
status: reference
version: 1
---
# Platformer

## Experience hypothesis
Precise movement, readable hazards and mastery through retry. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [movement](../../04-Patterns/Mechanics/movement.md)
- [jump-platforming](../../04-Patterns/Mechanics/jump-platforming.md)
- [collision-response](../../04-Patterns/Mechanics/collision-response.md)
- [camera-follow](../../04-Patterns/Mechanics/camera-follow.md)
- [dash-dodge](../../04-Patterns/Mechanics/dash-dodge.md)
- [tutorial-feedback](../../04-Patterns/Mechanics/tutorial-feedback.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `gameplay-programmer`
- `level-designer`
- `systems-designer`
- `playtest-analyst`
- `combat-designer`
- `ui-ux-designer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `2d` → gameplay-programmer
- `level` → level-designer
- `core-loop` → systems-designer
- `playtest` → playtest-analyst
- `3d` → gameplay-programmer
- `combat` → combat-designer
- `ui` → ui-ux-designer

- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Graybox a jump sequence and recovery point; test reach, control latency and retries.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Every required jump is possible under stated movement limits; failed attempts reset consistently. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
