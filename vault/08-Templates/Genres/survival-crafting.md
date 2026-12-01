---
id: survival-crafting
type: genre-template
status: reference
version: 1
---
# Survival & Crafting

## Experience hypothesis
Resource pressure, shelter and recovery with transparent constraints. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [gathering](../../04-Patterns/Mechanics/gathering.md)
- [inventory](../../04-Patterns/Mechanics/inventory.md)
- [crafting](../../04-Patterns/Mechanics/crafting.md)
- [survival-needs](../../04-Patterns/Mechanics/survival-needs.md)
- [durability](../../04-Patterns/Mechanics/durability.md)
- [construction](../../04-Patterns/Mechanics/construction.md)
- [weather](../../04-Patterns/Mechanics/weather.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `economy-designer`
- `systems-designer`
- `gameplay-programmer`
- `technical-director`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `economy` → economy-designer
- `emergent` → systems-designer
- `3d` → gameplay-programmer
- `balance` → systems-designer
- `technical-director` → technical-director

- [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md)
- [prototype-workflow](../../../.agents/skills/prototype-workflow/SKILL.md)
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [engine-selection](../../../.agents/skills/engine-selection/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Prototype one resource loop, one need and one shelter; tune scarcity only after testing.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
No duplicated resources or irreversible failure caused by an undefined timer. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
