---
id: metroidvania
type: genre-template
status: reference
version: 1
---
# Metroidvania

## Experience hypothesis
Interconnected exploration with meaningful ability gates. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [movement](../../04-Patterns/Mechanics/movement.md)
- [jump-platforming](../../04-Patterns/Mechanics/jump-platforming.md)
- [ability-gates](../../04-Patterns/Mechanics/ability-gates.md)
- [progression](../../04-Patterns/Mechanics/progression.md)
- [fast-travel](../../04-Patterns/Mechanics/fast-travel.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `level-designer`
- `gameplay-programmer`
- `systems-designer`
- `narrative-designer`
- `technical-director`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `level` → level-designer
- `2d` → gameplay-programmer
- `progression` → systems-designer
- `narrative` → narrative-designer
- `technical-director` → technical-director

- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [narrative-design](../../../.agents/skills/narrative-design/SKILL.md)
- [experience-pillars](../../../.agents/skills/experience-pillars/SKILL.md)
- [engine-selection](../../../.agents/skills/engine-selection/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

## Vertical slice
1. Prototype two connected rooms, one gate, one unlock and a return path.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Reachability graph proves required progression; optional shortcuts cannot softlock the player. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
