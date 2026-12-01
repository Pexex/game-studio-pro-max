---
id: match-three
type: genre-template
status: reference
version: 1
---
# Match-3 & Tile Puzzle

## Experience hypothesis
Readable pattern recognition and predictable cascades. Confirm with the producer; genre labels do not mandate every mechanic.

## Candidate mechanic set
- [match-tiles](../../04-Patterns/Mechanics/match-tiles.md)
- [puzzle-state](../../04-Patterns/Mechanics/puzzle-state.md)
- [objective-score](../../04-Patterns/Mechanics/objective-score.md)
- [progression](../../04-Patterns/Mechanics/progression.md)

Use the Composer to add reference prerequisites or exclude unwanted patterns. No automatic implementation.

## Starting roles
- `studio-director`
- `systems-designer`
- `ui-ux-designer`
- `qa-engineer`
- `qa-director`

## Domains and skills
- `balance` → systems-designer
- `core-loop` → systems-designer
- `ui` → ui-ux-designer
- `progression` → systems-designer

- [balance-math](../../../.agents/skills/balance-math/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)
- [core-loop-design](../../../.agents/skills/core-loop-design/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [progression-design](../../../.agents/skills/progression-design/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)

## Vertical slice
1. Build a small board, legal swap, match and refill.
2. Implement only the selected rules with placeholders and record project-specific parameters.
3. Obtain independent review and test uncoached play before adding content.

## Acceptance gate
Dead boards, overlap matches and cascade termination are tested. Record actual evidence, limitations and accessibility checks.

## Private vault
Maintain vision, GDD, project state, decisions and backlog. Add only relevant cards. Use native host intelligence, free local tools and explicit approvals.
