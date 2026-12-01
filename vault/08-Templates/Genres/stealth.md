---
id: stealth
type: genre-template
status: reference
version: 1
---
# Stealth

## Experience hypothesis
Observation, planning, avoidance and recovery from detection. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [movement](../../04-Patterns/Mechanics/movement.md)
- [stealth-detection](../../04-Patterns/Mechanics/stealth-detection.md)
- [alarm-investigation](../../04-Patterns/Mechanics/alarm-investigation.md)
- [enemy-ai](../../04-Patterns/Mechanics/enemy-ai.md)
- [cover-line-of-sight](../../04-Patterns/Mechanics/cover-line-of-sight.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `level-designer`
- `combat-designer`
- `gameplay-programmer`
- `playtest-analyst`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `level` → level-designer
- `combat` → combat-designer
- `3d` → gameplay-programmer
- `playtest` → playtest-analyst
- `2d` → gameplay-programmer

- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Graybox one patrol, one occluder and one alternative route; test detection recovery.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
NPC knowledge follows documented perception, not hidden omniscience. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
