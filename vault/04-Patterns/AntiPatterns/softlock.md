---
id: softlock
type: design-anti-pattern
category: state
status: reference
version: 1
---
# Unintended softlock

## Risk hypothesis
The game remains active but required progress cannot be reached from a legal state.

## Observable signal
A consumed resource, missing target or blocked path prevents every required transition. Treat this as a hypothesis until evidence is collected.

## Alternatives and tradeoffs
Add reachability checks, bounded fallback, recovery route or restart with explicit consequences.

## Verification
Test gate graph, seed corpus, out-of-order events and reload from edge states. Record expected and observed behavior, baseline, limitations and next decision.

## When it may be intentional
An intentionally terminal failure must be recognized as such and offer clear exit or reset.

## Related mechanics
- [ability-gates](../Mechanics/ability-gates.md)
- [procedural-layout](../Mechanics/procedural-layout.md)
- [quest-state](../Mechanics/quest-state.md)
- [puzzle-state](../Mechanics/puzzle-state.md)

This is an original review reference, not an automatic diagnosis. Do not change the design without approval or assert that tests have occurred.
