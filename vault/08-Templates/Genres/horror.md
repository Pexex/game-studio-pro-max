---
id: horror
type: genre-template
status: reference
version: 1
---
# Survival Horror

## Experience hypothesis
Tension, uncertainty, readable danger and relief. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [fear-pressure](../../04-Patterns/Mechanics/fear-pressure.md)
- [limited-light](../../04-Patterns/Mechanics/limited-light.md)
- [stealth-detection](../../04-Patterns/Mechanics/stealth-detection.md)
- [enemy-ai](../../04-Patterns/Mechanics/enemy-ai.md)
- [survival-needs](../../04-Patterns/Mechanics/survival-needs.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `level-designer`
- `player-psychology-specialist`
- `combat-designer`
- `accessibility-specialist`
- `systems-designer`
- `technical-director`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `level` → level-designer
- `player-psychology` → player-psychology-specialist
- `combat` → combat-designer
- `accessibility` → accessibility-specialist
- `balance` → systems-designer
- `technical-director` → technical-director

- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [player-psychology](../../../.agents/skills/player-psychology/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [engine-selection](../../../.agents/skills/engine-selection/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Build one threat encounter and one safe recovery route; test tension and alternative cues.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Critical routes remain readable; intensity and accessibility options are documented. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
