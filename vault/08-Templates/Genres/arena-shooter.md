---
id: arena-shooter
type: genre-template
status: reference
version: 1
---
# Arena Shooter

## Experience hypothesis
Readable targeting, spatial control and short matches. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [movement](../../04-Patterns/Mechanics/movement.md)
- [dash-dodge](../../04-Patterns/Mechanics/dash-dodge.md)
- [projectile-ballistics](../../04-Patterns/Mechanics/projectile-ballistics.md)
- [health-damage](../../04-Patterns/Mechanics/health-damage.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)
- [enemy-ai](../../04-Patterns/Mechanics/enemy-ai.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `combat-designer`
- `gameplay-programmer`
- `systems-designer`
- `performance-engineer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `combat` → combat-designer
- `3d` → gameplay-programmer
- `core-loop` → systems-designer
- `performance` → performance-engineer
- `2d` → gameplay-programmer

- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

## Vertical slice
1. Prototype one arena, one projectile and scoring reset.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Hits and scores resolve once; projectile and input behavior are repeatable. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
