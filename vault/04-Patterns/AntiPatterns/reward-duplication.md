---
id: reward-duplication
type: design-anti-pattern
category: state
status: reference
version: 1
---
# Duplicate reward transaction

## Risk hypothesis
Repeated or interrupted events grant the same reward multiple times.

## Observable signal
Retry, reload or concurrent completion increases the ledger without new eligible work. Treat this as a hypothesis until evidence is collected.

## Alternatives and tradeoffs
Use stable event IDs, atomic transactions and idempotent completion.

## Verification
Replay event, interrupt write, reload and check conservation and exactly-once reward policy. Record expected and observed behavior, baseline, limitations and next decision.

## When it may be intentional
Repeatable rewards are valid when every eligible completion is distinct and intended.

## Related mechanics
- [loot-table](../Mechanics/loot-table.md)
- [crafting](../Mechanics/crafting.md)
- [quest-state](../Mechanics/quest-state.md)
- [save-checkpoint](../Mechanics/save-checkpoint.md)

This is an original review reference, not an automatic diagnosis. Do not change the design without approval or assert that tests have occurred.
