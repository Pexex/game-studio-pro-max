---
id: city-builder
type: genre-template
status: reference
version: 1
---
# City Builder & Colony Sim

## Experience hypothesis
Interdependent infrastructure and recoverable resource shortages. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [construction](../../04-Patterns/Mechanics/construction.md)
- [production-chain](../../04-Patterns/Mechanics/production-chain.md)
- [power-network](../../04-Patterns/Mechanics/power-network.md)
- [path-routing](../../04-Patterns/Mechanics/path-routing.md)
- [economy-sinks](../../04-Patterns/Mechanics/economy-sinks.md)
- [day-night](../../04-Patterns/Mechanics/day-night.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `economy-designer`
- `systems-designer`
- `ui-ux-designer`
- `telemetry-analyst`
- `technical-director`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `economy` → economy-designer
- `emergent` → systems-designer
- `ui` → ui-ux-designer
- `telemetry` → telemetry-analyst
- `technical-director` → technical-director

- [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md)
- [prototype-workflow](../../../.agents/skills/prototype-workflow/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [game-telemetry](../../../.agents/skills/game-telemetry/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [engine-selection](../../../.agents/skills/engine-selection/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Model a small district with two resource consumers and a utility network.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Conservation, bottlenecks and disconnected networks behave as specified. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
