---
id: fighting-game
type: genre-template
status: reference
version: 1
---
# Fighting Game

## Experience hypothesis
Timing, spacing, counterplay and readable attack states. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [health-damage](../../04-Patterns/Mechanics/health-damage.md)
- [parry-block](../../04-Patterns/Mechanics/parry-block.md)
- [combo-chain](../../04-Patterns/Mechanics/combo-chain.md)
- [dash-dodge](../../04-Patterns/Mechanics/dash-dodge.md)
- [stamina](../../04-Patterns/Mechanics/stamina.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `combat-designer`
- `systems-designer`
- `gameplay-programmer`
- `playtest-analyst`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `combat` → combat-designer
- `balance` → systems-designer
- `2d` → gameplay-programmer
- `playtest` → playtest-analyst
- `core-loop` → systems-designer

- [combat-design](../../../.agents/skills/combat-design/SKILL.md)
- [encounter-design](../../../.agents/skills/encounter-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Prototype two fighters, one attack and one defense; inspect frame windows.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Timing, cancel and simultaneous hit rules are explicit and repeatable. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
