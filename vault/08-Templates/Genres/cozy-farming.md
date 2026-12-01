---
id: cozy-farming
type: genre-template
status: reference
version: 1
---
# Cozy & Farming

## Experience hypothesis
Low-pressure daily routines, meaningful relationships and sustainable progression. Confirm or replace this with the producer's approved pillars.

## Suggested team
- `studio-director`
- `systems-designer`
- `economy-designer`
- `narrative-designer`
- `gameplay-programmer`
- `ui-ux-designer`
- `game-design-director`
- `art-director`
- `audio-director`
- `qa-engineer`
- `qa-director`

Roles are available on demand, not simultaneous workers. Use a single parent session where adequate. Inspect installation before adding --apply; change codex to claude or antigravity as needed.

```bash
python -m tools.studio_install install --host codex --target ../my-game --profile custom --role studio-director --role systems-designer --role economy-designer --role narrative-designer --role gameplay-programmer --role ui-ux-designer --role game-design-director --role art-director --role audio-director --role qa-engineer --role qa-director --skill core-loop-design --skill game-feel --skill economy-simulation --skill progression-design --skill narrative-design --skill experience-pillars --skill 3d-gameplay --skill game-ux --skill accessibility-design --skill emergent-gameplay --skill scope-prioritization --skill playtesting
```

## Optional mechanics
- [gathering](../../04-Patterns/Mechanics/gathering.md)
- [inventory](../../04-Patterns/Mechanics/inventory.md)
- [crafting](../../04-Patterns/Mechanics/crafting.md)
- [day-night](../../04-Patterns/Mechanics/day-night.md)
- [relationship](../../04-Patterns/Mechanics/relationship.md)
- [shop](../../04-Patterns/Mechanics/shop.md)
- [progression](../../04-Patterns/Mechanics/progression.md)

The initial team includes the routing owners of the suggested mechanics. Do not invoke them unless needed.

## Suggested skills and domains
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [narrative-design](../../../.agents/skills/narrative-design/SKILL.md)
- [experience-pillars](../../../.agents/skills/experience-pillars/SKILL.md)
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

- `core-loop`: systems-designer
- `economy`: economy-designer
- `narrative`: narrative-designer
- `3d`: gameplay-programmer
- `ui`: ui-ux-designer

## Vertical-slice workflow (proposal)
1. One repeatable daily routine with one resource and one NPC.
2. Add one recipe, one relationship consequence and persistence.
3. Uncoached playtest: next goal, clarity, pacing and recovery after missed activity.

## Minimum acceptance gates
- Day rollover and inventory transactions remain consistent after reload.
- A player can stop, resume and progress without mandatory repetitive grind.
- Independent review records actual tests; untested claims remain explicit.

## Private vault setup
Create project notes for PROJECT_STATE.md, VISION.md, GDD.md, DECISIONS.md and BACKLOG.md; add only relevant art, technical or narrative notes. Copy chosen mechanic patterns to ordinary notes inside the project directory (e.g. Mechanics/). Use the existing context pack or MCP with project-relative paths. Do not publish private project information.

## Out of scope by default
Unapproved additional mechanics, online services, paid inference, content expansion before the slice and automatic release.
