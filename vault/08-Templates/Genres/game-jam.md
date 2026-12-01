---
id: game-jam
type: genre-template
status: reference
version: 1
---
# Game Jam

## Experience hypothesis
One clear playable idea under a fixed time and asset budget. Confirm or replace this with the producer's approved pillars.

## Suggested team
- `studio-director`
- `game-producer`
- `systems-designer`
- `gameplay-programmer`
- `playtest-analyst`
- `qa-engineer`
- `qa-director`

Roles are available on demand, not simultaneous workers. Use a single parent session where adequate. Inspect installation before adding --apply; change codex to claude or antigravity as needed.

```bash
python -m tools.studio_install install --host codex --target ../my-game --profile custom --role studio-director --role game-producer --role systems-designer --role gameplay-programmer --role playtest-analyst --role qa-engineer --role qa-director --skill scope-prioritization --skill core-loop-design --skill game-feel --skill 2d-gameplay --skill playtesting --skill game-ux
```

## Optional mechanics
- [movement](../../04-Patterns/Mechanics/movement.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)
- [tutorial-feedback](../../04-Patterns/Mechanics/tutorial-feedback.md)

Optional mechanic adoption may require additional roles not in the initial team: `ui-ux-designer`. Add only needed roles via --role and inspect the installation first.

## Suggested skills and domains
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)

- `scope`: game-producer
- `core-loop`: systems-designer
- `2d`: gameplay-programmer
- `playtest`: playtest-analyst

## Vertical-slice workflow (proposal)
1. Define one verb, one goal and hard cut list.
2. Build playable start-to-finish loop with placeholders; add only essential feedback.
3. Package a local build and run a fresh-player smoke test.

## Minimum acceptance gates
- Playable start, action, outcome and restart exist before polish.
- All included assets have provenance and the build is reproducible.
- Independent review records actual tests; untested claims remain explicit.

## Private vault setup
Create project notes for PROJECT_STATE.md, VISION.md, GDD.md, DECISIONS.md and BACKLOG.md; add only relevant art, technical or narrative notes. Copy chosen mechanic patterns to ordinary notes inside the project directory (e.g. Mechanics/). Use the existing context pack or MCP with project-relative paths. Do not publish private project information.

## Out of scope by default
Unapproved additional mechanics, online services, paid inference, content expansion before the slice and automatic release.
