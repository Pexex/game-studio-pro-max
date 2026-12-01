---
id: scarcity-trap
type: design-anti-pattern
category: economy
status: reference
version: 1
---
# Scarcity trap

## Risk hypothesis
A resource deficit removes all legal ways to recover, generating an unintended failure loop.

## Observable signal
Zero-resource state blocks recovery actions and the reset path is unclear or excessively costly. Treat this as a hypothesis until evidence is collected.

## Alternatives and tradeoffs
Provide an explicit recovery path, reserve, safe action or clearly signaled restart.

## Verification
Test depletion and failure recovery at zero resource and under missed timing. Record expected and observed behavior, baseline, limitations and next decision.

## When it may be intentional
Deliberate irreversible failure can suit a clearly explained permadeath mode.

## Related mechanics
- [stamina](../Mechanics/stamina.md)
- [survival-needs](../Mechanics/survival-needs.md)
- [durability](../Mechanics/durability.md)

This is an original review reference, not an automatic diagnosis. Do not change the design without approval or assert that tests have occurred.
