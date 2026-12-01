---
id: educational-game
type: genre-template
status: reference
version: 1
---
# Educational Game

## Experience hypothesis
Learning objective aligned to meaningful practice and feedback. Confirm or replace this with the producer's approved pillars.

## Suggested team
- `studio-director`
- `systems-designer`
- `ui-ux-designer`
- `accessibility-specialist`
- `playtest-analyst`
- `gameplay-programmer`
- `game-design-director`
- `qa-engineer`
- `qa-director`

Roles are available on demand, not simultaneous workers. Use a single parent session where adequate. Inspect installation before adding --apply; change codex to claude or antigravity as needed.

```bash
python -m tools.studio_install install --host codex --target ../my-game --profile custom --role studio-director --role systems-designer --role ui-ux-designer --role accessibility-specialist --role playtest-analyst --role gameplay-programmer --role game-design-director --role qa-engineer --role qa-director --skill core-loop-design --skill game-feel --skill game-ux --skill accessibility-design --skill playtesting --skill 2d-gameplay --skill progression-design --skill quest-design --skill scope-prioritization
```

## Optional mechanics
- [tutorial-feedback](../../04-Patterns/Mechanics/tutorial-feedback.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)
- [progression](../../04-Patterns/Mechanics/progression.md)
- [quest-state](../../04-Patterns/Mechanics/quest-state.md)

Optional mechanic adoption may require additional roles not in the initial team: `quest-designer`. Add only needed roles via --role and inspect the installation first.

## Suggested skills and domains
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [quest-design](../../../.agents/skills/quest-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

- `core-loop`: systems-designer
- `ui`: ui-ux-designer
- `accessibility`: accessibility-specialist
- `playtest`: playtest-analyst
- `2d`: gameplay-programmer

## Vertical-slice workflow (proposal)
1. Define observable learning objective and baseline assessment; prototype one practice action.
2. Add explanatory feedback and a transfer task; avoid equating points with learning.
3. Evaluate learning evidence separately from engagement, with consent and accessibility.

## Minimum acceptance gates
- Gameplay requires practicing the target skill, not unrelated guessing.
- Assessment evidence and privacy limitations are explicit; no unsupported educational claims.
- Independent review records actual tests; untested claims remain explicit.

## Private vault setup
Create project notes for PROJECT_STATE.md, VISION.md, GDD.md, DECISIONS.md and BACKLOG.md; add only relevant art, technical or narrative notes. Copy chosen mechanic patterns to ordinary notes inside the project directory (e.g. Mechanics/). Use the existing context pack or MCP with project-relative paths. Do not publish private project information.

## Out of scope by default
Unapproved additional mechanics, online services, paid inference, content expansion before the slice and automatic release.
