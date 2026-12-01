---
id: deckbuilder
type: genre-template
status: reference
version: 1
---
# Deckbuilder

## Experience hypothesis
Meaningful card choices, resource limits and combinations. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [deck-zones](../../04-Patterns/Mechanics/deck-zones.md)
- [card-costs](../../04-Patterns/Mechanics/card-costs.md)
- [effect-resolution](../../04-Patterns/Mechanics/effect-resolution.md)
- [deck-construction](../../04-Patterns/Mechanics/deck-construction.md)
- [turn-order](../../04-Patterns/Mechanics/turn-order.md)
- [loot-table](../../04-Patterns/Mechanics/loot-table.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `systems-designer`
- `economy-designer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `core-loop` → systems-designer
- `balance` → systems-designer
- `emergent` → systems-designer
- `progression` → systems-designer
- `loot` → economy-designer

- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [emergent-gameplay](../../../.agents/skills/emergent-gameplay/SKILL.md)
- [prototype-workflow](../../../.agents/skills/prototype-workflow/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [loot-design](../../../.agents/skills/loot-design/SKILL.md)
- [randomness](../../../.agents/skills/randomness/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Implement a small deck, one turn loop and a reward choice.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Card zone conservation, legal costs and effect resolution are tested. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
