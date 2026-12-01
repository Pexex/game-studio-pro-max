---
id: unearned-randomness
type: design-anti-pattern
category: balance
status: reference
version: 1
---
# Uncommunicated randomness

## Risk hypothesis
Random outcomes defeat meaningful planning because constraints or probabilities are opaque or poorly bounded.

## Observable signal
Repeated seeds yield impossible objectives or players infer a false guarantee. Treat this as a hypothesis until evidence is collected.

## Alternatives and tradeoffs
State relevant rules, constrain generation, offer recovery and record seeds.

## Verification
Test seed corpus, probability assumptions, bounded retries and player comprehension. Record expected and observed behavior, baseline, limitations and next decision.

## When it may be intentional
Surprise is valuable when stakes and recovery are compatible with the intended experience.

## Related mechanics
- [loot-table](../Mechanics/loot-table.md)
- [procedural-layout](../Mechanics/procedural-layout.md)
- [match-tiles](../Mechanics/match-tiles.md)

This is an original review reference, not an automatic diagnosis. Do not change the design without approval or assert that tests have occurred.
