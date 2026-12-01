---
id: cooperative-action
type: genre-template
status: reference
version: 1
---
# Cooperative Action

## Experience hypothesis
Coordination, recovery and shared objectives. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [network-state-sync](../../04-Patterns/Mechanics/network-state-sync.md)
- [cooperative-revive](../../04-Patterns/Mechanics/cooperative-revive.md)
- [health-damage](../../04-Patterns/Mechanics/health-damage.md)
- [movement](../../04-Patterns/Mechanics/movement.md)
- [team-objectives](../../04-Patterns/Mechanics/team-objectives.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `software-architect`
- `combat-designer`
- `gameplay-programmer`
- `playtest-analyst`
- `systems-designer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `multiplayer` → software-architect
- `combat` → combat-designer
- `3d` → gameplay-programmer
- `playtest` → playtest-analyst
- `2d` → gameplay-programmer
- `core-loop` → systems-designer

- [multiplayer-systems](../../../.agents/skills/multiplayer-systems/SKILL.md)
- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [3d-gameplay](../../../.agents/skills/3d-gameplay/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Prototype a local/controlled two-client session with one shared objective.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Authority, disconnects and revive races are tested before expanding. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
