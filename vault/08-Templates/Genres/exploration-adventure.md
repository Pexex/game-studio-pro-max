---
id: exploration-adventure
type: genre-template
status: reference
version: 1
---
# Exploration Adventure

## Experience hypothesis
Discovery, navigation and environmental storytelling. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [movement](../../04-Patterns/Mechanics/movement.md)
- [camera-follow](../../04-Patterns/Mechanics/camera-follow.md)
- [climb-grapple](../../04-Patterns/Mechanics/climb-grapple.md)
- [photo-discovery](../../04-Patterns/Mechanics/photo-discovery.md)
- [ability-gates](../../04-Patterns/Mechanics/ability-gates.md)
- [quest-state](../../04-Patterns/Mechanics/quest-state.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `level-designer`
- `gameplay-programmer`
- `narrative-designer`
- `systems-designer`
- `quest-designer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `level` → level-designer
- `3d` → gameplay-programmer
- `narrative` → narrative-designer
- `core-loop` → systems-designer
- `2d` → gameplay-programmer
- `quest` → quest-designer

- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [narrative-design](../../../.agents/skills/narrative-design/SKILL.md)
- [experience-pillars](../../../.agents/skills/experience-pillars/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [quest-design](../../../.agents/skills/quest-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

## Vertical slice
1. Build a small explorable location, one landmark and one discovery.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Required route and discovery are reachable with clear recovery. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
