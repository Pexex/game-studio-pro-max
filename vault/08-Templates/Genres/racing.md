---
id: racing
type: genre-template
status: reference
version: 1
---
# Racing & Driving

## Experience hypothesis
Responsive handling, racing lines and fair lap validation. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [vehicle-handling](../../04-Patterns/Mechanics/vehicle-handling.md)
- [race-checkpoints](../../04-Patterns/Mechanics/race-checkpoints.md)
- [collision-response](../../04-Patterns/Mechanics/collision-response.md)
- [camera-follow](../../04-Patterns/Mechanics/camera-follow.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `gameplay-programmer`
- `systems-designer`
- `performance-engineer`
- `playtest-analyst`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `3d` → gameplay-programmer
- `core-loop` → systems-designer
- `performance` → performance-engineer
- `playtest` → playtest-analyst

- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Graybox one track, a vehicle and ordered checkpoints.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Handling is repeatable under test settings; shortcuts do not award invalid laps. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
