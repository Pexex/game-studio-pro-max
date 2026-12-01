---
id: strategy-management
type: genre-template
status: reference
version: 1
---
# Strategy & Management

## Experience hypothesis
Resource tradeoffs, understandable systems and sustainable economies. Confirm or replace this with the producer's approved pillars.

## Suggested team
- `studio-director`
- `economy-designer`
- `systems-designer`
- `ui-ux-designer`
- `telemetry-analyst`
- `gameplay-programmer`
- `technical-director`
- `qa-engineer`
- `qa-director`

Roles are available on demand, not simultaneous workers. Use a single parent session where adequate. Inspect installation before adding --apply; change codex to claude or antigravity as needed.

```bash
python -m tools.studio_install install --host codex --target ../my-game --profile custom --role studio-director --role economy-designer --role systems-designer --role ui-ux-designer --role telemetry-analyst --role gameplay-programmer --role technical-director --role qa-engineer --role qa-director --skill economy-simulation --skill progression-design --skill emergent-gameplay --skill prototype-workflow --skill core-loop-design --skill game-feel --skill game-ux --skill accessibility-design --skill game-telemetry --skill playtesting --skill 2d-gameplay --skill game-development-routing --skill scope-prioritization
```

## Optional mechanics
- [economy-sinks](../../04-Patterns/Mechanics/economy-sinks.md)
- [inventory](../../04-Patterns/Mechanics/inventory.md)
- [shop](../../04-Patterns/Mechanics/shop.md)
- [crafting](../../04-Patterns/Mechanics/crafting.md)
- [day-night](../../04-Patterns/Mechanics/day-night.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)

The initial team includes the routing owners of the suggested mechanics. Do not invoke them unless needed.

## Suggested skills and domains
- [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md)
- [prototype-workflow](../../../.agents/skills/prototype-workflow/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [game-telemetry](../../../.agents/skills/game-telemetry/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

- `economy`: economy-designer
- `emergent`: systems-designer
- `core-loop`: systems-designer
- `ui`: ui-ux-designer
- `telemetry`: telemetry-analyst
- `2d`: gameplay-programmer

## Vertical-slice workflow (proposal)
1. Build a local simulation of one source, one sink and one decision.
2. Expose state and consequences in a simple UI; add one production chain.
3. Test zero-income, overflow, runaway growth and strategy diversity.

## Minimum acceptance gates
- Resource ledger remains consistent across transactions and time steps.
- Players can understand why outcomes changed without hidden rules.
- Independent review records actual tests; untested claims remain explicit.

## Private vault setup
Create project notes for PROJECT_STATE.md, VISION.md, GDD.md, DECISIONS.md and BACKLOG.md; add only relevant art, technical or narrative notes. Copy chosen mechanic patterns to ordinary notes inside the project directory (e.g. Mechanics/). Use the existing context pack or MCP with project-relative paths. Do not publish private project information.

## Out of scope by default
Unapproved additional mechanics, online services, paid inference, content expansion before the slice and automatic release.
