---
id: action-rpg
type: genre-template
status: reference
version: 1
---
# Action RPG

## Experience hypothesis
Responsive combat, readable threats and varied progression. Confirm or replace this with the producer's approved pillars.

## Suggested team
- `studio-director`
- `combat-designer`
- `systems-designer`
- `economy-designer`
- `gameplay-programmer`
- `performance-engineer`
- `game-design-director`
- `animation-designer`
- `sound-designer`
- `qa-engineer`
- `qa-director`

Roles are available on demand, not simultaneous workers. Use a single parent session where adequate. Inspect installation before adding --apply; change codex to claude or antigravity as needed.

```bash
python -m tools.studio_install install --host codex --target ../my-game --profile custom --role studio-director --role combat-designer --role systems-designer --role economy-designer --role gameplay-programmer --role performance-engineer --role game-design-director --role animation-designer --role sound-designer --role qa-engineer --role qa-director --skill combat-design --skill encounter-design --skill game-feel --skill balance-math --skill playtesting --skill loot-design --skill randomness --skill 3d-gameplay --skill game-development-routing --skill progression-design --skill scope-prioritization
```

## Optional mechanics
- [movement](../../04-Patterns/Mechanics/movement.md)
- [health-damage](../../04-Patterns/Mechanics/health-damage.md)
- [cooldown](../../04-Patterns/Mechanics/cooldown.md)
- [stamina](../../04-Patterns/Mechanics/stamina.md)
- [status-effects](../../04-Patterns/Mechanics/status-effects.md)
- [loot-table](../../04-Patterns/Mechanics/loot-table.md)
- [progression](../../04-Patterns/Mechanics/progression.md)

The initial team includes the routing owners of the suggested mechanics. Do not invoke them unless needed.

## Suggested skills and domains
- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [loot-design](../../../.agents/skills/loot-design/SKILL.md)
- [randomness](../../../.agents/skills/randomness/SKILL.md)
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

- `combat`: combat-designer
- `balance`: systems-designer
- `loot`: economy-designer
- `3d`: gameplay-programmer
- `performance`: performance-engineer

## Vertical-slice workflow (proposal)
1. Graybox one player verb and one enemy with counterplay.
2. Add a resource constraint, loot and one unlock.
3. Measure input feedback, avoidable damage and time-to-defeat.

## Minimum acceptance gates
- Damage and rewards are applied once per event.
- Threats are readable and counterplay is verified at representative difficulty.
- Independent review records actual tests; untested claims remain explicit.

## Private vault setup
Create project notes for PROJECT_STATE.md, VISION.md, GDD.md, DECISIONS.md and BACKLOG.md; add only relevant art, technical or narrative notes. Copy chosen mechanic patterns to ordinary notes inside the project directory (e.g. Mechanics/). Use the existing context pack or MCP with project-relative paths. Do not publish private project information.

## Out of scope by default
Unapproved additional mechanics, online services, paid inference, content expansion before the slice and automatic release.
