---
id: network-trust
type: design-anti-pattern
category: multiplayer
status: reference
version: 1
---
# Client-authoritative competitive state

## Risk hypothesis
A client can assert a score, resource or effect without trusted validation.

## Observable signal
Replayed or malformed requests modify state outside legal game rules. Treat this as a hypothesis until evidence is collected.

## Alternatives and tradeoffs
Validate intent at authority, use sequence IDs and minimize replicated hidden data.

## Verification
Test stale events, disconnects, reordered input and invalid state claims in an authorized fixture. Record expected and observed behavior, baseline, limitations and next decision.

## When it may be intentional
Local single-player prototypes do not require network authority; avoid premature networking.

## Related mechanics
- [network-state-sync](../Mechanics/network-state-sync.md)
- [team-objectives](../Mechanics/team-objectives.md)
- [card-costs](../Mechanics/card-costs.md)

This is an original review reference, not an automatic diagnosis. Do not change the design without approval or assert that tests have occurred.
