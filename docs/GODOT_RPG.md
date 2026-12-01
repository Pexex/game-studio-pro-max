# RPG Kit — Godot 4.3+ candidates

Three independent components: fixed equipment slots with additive integer modifiers, timed buffs/debuffs (same ID replaces and refreshes; distinct IDs add), cumulative XP with strictly increasing thresholds and deduplicated ordered grants. The demo combines attack modifiers and XP with manual turns. Base stats are illustrative constants. Equipment ownership, inventory transfers, combat integration, derived formulas, skill trees and persistence are not implemented. Status effects use a caller-owned monotonic tick and expire at the exact expiry tick. Loadout stats clamp to zero before demo effect addition; other ordering policies require explicit design.

Run from repository root:
```bash
godot --path examples/godot/mechanics-lab res://demo/rpg_lab.tscn
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_rpg.gd
```

24 written checks, not executed. No Godot runtime available. Structural references and catalog IDs checked only. No paid dependencies.
