---
id: real-time-strategy
type: genre-template
status: reference
version: 1
---
# Real-Time Strategy

## Experience hypothesis
Resource allocation, spatial control and readable command feedback. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [unit-commands](../../04-Patterns/Mechanics/unit-commands.md)
- [path-routing](../../04-Patterns/Mechanics/path-routing.md)
- [fog-of-war](../../04-Patterns/Mechanics/fog-of-war.md)
- [construction](../../04-Patterns/Mechanics/construction.md)
- [production-chain](../../04-Patterns/Mechanics/production-chain.md)
- [team-objectives](../../04-Patterns/Mechanics/team-objectives.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `economy-designer`
- `systems-designer`
- `level-designer`
- `ui-ux-designer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `economy` → economy-designer
- `emergent` → systems-designer
- `level` → level-designer
- `core-loop` → systems-designer
- `ui` → ui-ux-designer

- [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md)
- [prototype-workflow](../../../.agents/skills/prototype-workflow/SKILL.md)
- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

## Vertical slice
1. Prototype one worker, one resource, one production unit and an objective.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Queues and resource flows remain bounded; commands affect only owned units. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
