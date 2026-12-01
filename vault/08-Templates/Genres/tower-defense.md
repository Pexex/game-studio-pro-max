---
id: tower-defense
type: genre-template
status: reference
version: 1
---
# Tower Defense

## Experience hypothesis
Planning, placement and escalating wave tradeoffs. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [construction](../../04-Patterns/Mechanics/construction.md)
- [encounter-waves](../../04-Patterns/Mechanics/encounter-waves.md)
- [base-defense](../../04-Patterns/Mechanics/base-defense.md)
- [projectile-ballistics](../../04-Patterns/Mechanics/projectile-ballistics.md)
- [economy-sinks](../../04-Patterns/Mechanics/economy-sinks.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `combat-designer`
- `economy-designer`
- `level-designer`
- `systems-designer`
- `gameplay-programmer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `combat` → combat-designer
- `economy` → economy-designer
- `level` → level-designer
- `balance` → systems-designer
- `3d` → gameplay-programmer
- `core-loop` → systems-designer

- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Prototype a single route, tower and wave with a finite budget.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Spawn routes remain reachable and wave completion is bounded. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
