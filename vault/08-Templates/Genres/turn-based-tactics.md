---
id: turn-based-tactics
type: genre-template
status: reference
version: 1
---
# Turn-Based Tactics

## Experience hypothesis
Positioning, limited actions and legible turn resolution. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [turn-order](../../04-Patterns/Mechanics/turn-order.md)
- [action-points](../../04-Patterns/Mechanics/action-points.md)
- [grid-movement](../../04-Patterns/Mechanics/grid-movement.md)
- [cover-line-of-sight](../../04-Patterns/Mechanics/cover-line-of-sight.md)
- [health-damage](../../04-Patterns/Mechanics/health-damage.md)
- [status-effects](../../04-Patterns/Mechanics/status-effects.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `systems-designer`
- `level-designer`
- `combat-designer`
- `ui-ux-designer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `balance` → systems-designer
- `level` → level-designer
- `combat` → combat-designer
- `ui` → ui-ux-designer

- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Create one small grid battle with two units and an action budget.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Turn order, path cost and simultaneous effects are reproducible; no illegal action is accepted. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
