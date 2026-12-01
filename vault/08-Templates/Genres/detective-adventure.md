---
id: detective-adventure
type: genre-template
status: reference
version: 1
---
# Detective & Mystery

## Experience hypothesis
Evidence, reasoning and coherent narrative consequences. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [evidence-deduction](../../04-Patterns/Mechanics/evidence-deduction.md)
- [dialogue-choice](../../04-Patterns/Mechanics/dialogue-choice.md)
- [quest-state](../../04-Patterns/Mechanics/quest-state.md)
- [relationship](../../04-Patterns/Mechanics/relationship.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `quest-designer`
- `narrative-designer`
- `level-designer`
- `ui-ux-designer`
- `technical-director`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `quest` → quest-designer
- `narrative` → narrative-designer
- `level` → level-designer
- `ui` → ui-ux-designer
- `technical-director` → technical-director

- [quest-design](../../../.agents/skills/quest-design/SKILL.md)
- [narrative-design](../../../.agents/skills/narrative-design/SKILL.md)
- [experience-pillars](../../../.agents/skills/experience-pillars/SKILL.md)
- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [engine-selection](../../../.agents/skills/engine-selection/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

## Vertical slice
1. Prototype a short mystery with multiple clues and one deduction.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Every required inference has obtainable evidence; wrong guesses have fair recovery. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
