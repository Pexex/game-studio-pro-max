---
id: roguelike
type: genre-template
status: reference
version: 1
---
# Roguelike

## Experience hypothesis
Replayable runs, bounded procedural uncertainty and meaningful risk. Confirm or replace this with the producer's approved pillars.

## Suggested team
- `studio-director`
- `level-designer`
- `systems-designer`
- `combat-designer`
- `economy-designer`
- `gameplay-programmer`
- `game-design-director`
- `qa-engineer`
- `qa-director`

Roles are available on demand, not simultaneous workers. Use a single parent session where adequate. Inspect installation before adding --apply; change codex to claude or antigravity as needed.

```bash
python -m tools.studio_install install --host codex --target ../my-game --profile custom --role studio-director --role level-designer --role systems-designer --role combat-designer --role economy-designer --role gameplay-programmer --role game-design-director --role qa-engineer --role qa-director --skill level-design --skill encounter-design --skill emergent-gameplay --skill prototype-workflow --skill combat-design --skill game-feel --skill loot-design --skill randomness --skill 2d-gameplay --skill progression-design --skill game-development-routing --skill scope-prioritization --skill playtesting
```

## Optional mechanics
- [procedural-layout](../../04-Patterns/Mechanics/procedural-layout.md)
- [encounter-waves](../../04-Patterns/Mechanics/encounter-waves.md)
- [health-damage](../../04-Patterns/Mechanics/health-damage.md)
- [loot-table](../../04-Patterns/Mechanics/loot-table.md)
- [progression](../../04-Patterns/Mechanics/progression.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)

Optional mechanic adoption may require additional roles not in the initial team: `technical-director`. Add only needed roles via --role and inspect the installation first.

## Suggested skills and domains
- [level-design](../../../.agents/skills/level-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md)
- [prototype-workflow](../../../.agents/skills/prototype-workflow/SKILL.md)
- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [loot-design](../../../.agents/skills/loot-design/SKILL.md)
- [randomness](../../../.agents/skills/randomness/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

- `level`: level-designer
- `emergent`: systems-designer
- `combat`: combat-designer
- `loot`: economy-designer
- `2d`: gameplay-programmer

## Vertical-slice workflow (proposal)
1. Generate a connected seeded layout with start, exit and one encounter.
2. Add reward choice and explicit run reset; distinguish run/meta state.
3. Test a seed corpus for reachability, reward bounds and repetition.

## Minimum acceptance gates
- No disconnected required exit in tested seeds; failures use bounded fallback.
- Run reset preserves only intended meta progression.
- Independent review records actual tests; untested claims remain explicit.

## Private vault setup
Create project notes for PROJECT_STATE.md, VISION.md, GDD.md, DECISIONS.md and BACKLOG.md; add only relevant art, technical or narrative notes. Copy chosen mechanic patterns to ordinary notes inside the project directory (e.g. Mechanics/). Use the existing context pack or MCP with project-relative paths. Do not publish private project information.

## Out of scope by default
Unapproved additional mechanics, online services, paid inference, content expansion before the slice and automatic release.
