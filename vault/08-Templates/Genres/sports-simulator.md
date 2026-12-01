---
id: sports-simulator
type: genre-template
status: reference
version: 1
---
# Sports Simulator

## Experience hypothesis
Skill-based control, credible simulation and clear scoring. Confirm or replace this with the producer's approved pillars.

## Suggested team
- `studio-director`
- `gameplay-programmer`
- `systems-designer`
- `performance-engineer`
- `playtest-analyst`
- `technical-director`
- `animation-designer`
- `qa-engineer`
- `qa-director`

Roles are available on demand, not simultaneous workers. Use a single parent session where adequate. Inspect installation before adding --apply; change codex to claude or antigravity as needed.

```bash
python -m tools.studio_install install --host codex --target ../my-game --profile custom --role studio-director --role gameplay-programmer --role systems-designer --role performance-engineer --role playtest-analyst --role technical-director --role animation-designer --role qa-engineer --role qa-director --skill 3d-gameplay --skill game-feel --skill core-loop-design --skill balance-math --skill playtesting --skill game-development-routing --skill game-ux --skill scope-prioritization
```

## Optional mechanics
- [movement](../../04-Patterns/Mechanics/movement.md)
- [camera-follow](../../04-Patterns/Mechanics/camera-follow.md)
- [collision-response](../../04-Patterns/Mechanics/collision-response.md)
- [aim-and-charge](../../04-Patterns/Mechanics/aim-and-charge.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)
- [tutorial-feedback](../../04-Patterns/Mechanics/tutorial-feedback.md)

Optional mechanic adoption may require additional roles not in the initial team: `ui-ux-designer`. Add only needed roles via --role and inspect the installation first.

## Suggested skills and domains
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

- `3d`: gameplay-programmer
- `core-loop`: systems-designer
- `balance`: systems-designer
- `performance`: performance-engineer
- `playtest`: playtest-analyst

## Vertical-slice workflow (proposal)
1. Prototype movement and one repeatable ball contact in a graybox.
2. Add charge/aim, legal scoring and reset.
3. Compare trajectories and responsiveness across frame rates; test input-only play.

## Minimum acceptance gates
- Given equal initial conditions, trajectories agree within documented tolerance.
- Scoring, out-of-bounds and round reset follow explicit sport rules.
- Independent review records actual tests; untested claims remain explicit.

## Private vault setup
Create project notes for PROJECT_STATE.md, VISION.md, GDD.md, DECISIONS.md and BACKLOG.md; add only relevant art, technical or narrative notes. Copy chosen mechanic patterns to ordinary notes inside the project directory (e.g. Mechanics/). Use the existing context pack or MCP with project-relative paths. Do not publish private project information.

## Out of scope by default
Unapproved additional mechanics, online services, paid inference, content expansion before the slice and automatic release.
