---
id: visual-novel
type: genre-template
status: reference
version: 1
---
# Visual Novel

## Experience hypothesis
Character-driven choices and clear narrative state. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [dialogue-choice](../../04-Patterns/Mechanics/dialogue-choice.md)
- [relationship](../../04-Patterns/Mechanics/relationship.md)
- [quest-state](../../04-Patterns/Mechanics/quest-state.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `narrative-designer`
- `character-designer`
- `ui-ux-designer`
- `quest-designer`
- `technical-director`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `narrative` → narrative-designer
- `character-designer` → character-designer
- `ui` → ui-ux-designer
- `quest` → quest-designer
- `technical-director` → technical-director

- [narrative-design](../../../.agents/skills/narrative-design/SKILL.md)
- [experience-pillars](../../../.agents/skills/experience-pillars/SKILL.md)
- [game-art-pipeline](../../../.agents/skills/game-art-pipeline/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [quest-design](../../../.agents/skills/quest-design/SKILL.md)
- [engine-selection](../../../.agents/skills/engine-selection/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

## Vertical slice
1. Prototype two choices, one convergence and save/load.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
All reachable choices resolve; text navigation and accessibility are verified. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
