# Card Game Kit — Godot 4.3+ candidates

Four independent components plus a single-player encounter model and UI. Original example cards, no external assets or game-specific rules.

| Component | Contract |
|---|---|
| deck_rules.gd | Known card IDs, integer copy counts, configurable deck size and copy limits, stable unique instance IDs. |
| card_zones.gd | Draw, hand and discard; bounded hand; local seeded Fisher-Yates shuffle; recycle discard only when draw pile is empty. |
| card_costs.gd | Nonnegative integer energy; all-or-nothing payment; refill once per increasing turn. |
| card_effects.gd | Validate whole batch before enqueue; FIFO damage/heal effects; stop and discard remaining effects on enemy defeat. |

The encounter starts with 20 player HP, 18 enemy HP, 3 energy per turn and 3 drawn cards. Strike costs 1 and deals 6 damage; Mend costs 1 and heals 4; Heavy Strike costs 2 and deals 10. End turn discards hand, applies 3 enemy damage, then refills/draws if alive. Values are illustrative. A monotonic revision rejects stale actions, including across restarts of the same model. State is local, mutable and synchronous; callers must not bypass model ownership or modify public HP/revision fields. Same seed plus same action sequence is intended to reproduce draws in the same Godot version, not a cross-version replay guarantee.

Run from repository root:
```bash
godot --path examples/godot/mechanics-lab res://demo/card_lab.tscn
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_cards.gd
```

38 written check statements cover deck legality, instance conservation, seeded setup, recycling, costs, atomic effect enqueue, ordered resolution, stale actions and encounter termination. They have **not** been executed. Engine parsing, actual RNG behavior and UI remain unverified. No stack/priority, reactive triggers, target selection, multiplayer, persistent collection, drafting UI, arbitrary scripting, or card art. Deck rules accept trusted definitions; they do not validate arbitrary card effect data. Turn order is a local encounter rule, not a reusable turn scheduler. The demo does not expose a deck editor.
