---
id: timing-ambiguity
type: design-anti-pattern
category: state
status: reference
version: 1
---
# Ambiguous timing and order

## Risk hypothesis
Two valid events interact without defined resolution order or clock.

## Observable signal
Identical input produces inconsistent results under different update orders. Treat this as a hypothesis until evidence is collected.

## Alternatives and tradeoffs
Define authority, stable priority, time units and simultaneous-event behavior.

## Verification
Test equal timestamps, boundary ticks, pause and replay. Record expected and observed behavior, baseline, limitations and next decision.

## When it may be intentional
Explicitly stochastic tie resolution can be valid when seeded or recorded.

## Related mechanics
- [turn-order](../Mechanics/turn-order.md)
- [effect-resolution](../Mechanics/effect-resolution.md)
- [cooldown](../Mechanics/cooldown.md)
- [parry-block](../Mechanics/parry-block.md)

This is an original review reference, not an automatic diagnosis. Do not change the design without approval or assert that tests have occurred.
