---
id: factory-automation
type: genre-template
status: reference
version: 1
---
# Factory & Automation

## Experience hypothesis
Production throughput, routing and optimization. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [construction](../../04-Patterns/Mechanics/construction.md)
- [production-chain](../../04-Patterns/Mechanics/production-chain.md)
- [path-routing](../../04-Patterns/Mechanics/path-routing.md)
- [power-network](../../04-Patterns/Mechanics/power-network.md)
- [crafting](../../04-Patterns/Mechanics/crafting.md)
- [inventory](../../04-Patterns/Mechanics/inventory.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `economy-designer`
- `systems-designer`
- `ui-ux-designer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `economy` → economy-designer
- `emergent` → systems-designer
- `ui` → ui-ux-designer

- [economy-simulation](../../../.agents/skills/economy-simulation/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md)
- [prototype-workflow](../../../.agents/skills/prototype-workflow/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

## Vertical slice
1. Build one input-output chain with buffers and a deliberate bottleneck.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Backpressure prevents duplication; throughput measurements match assumptions. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
