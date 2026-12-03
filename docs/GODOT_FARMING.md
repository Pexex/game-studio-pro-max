# Farming Kit — Godot 4.3+ candidates

Three components: explicit calendar (four seasons, configurable days per season), deterministic weather (rain every third absolute day except winter snow), and a single crop plot with daily watering and growth. The example has four seeds, capacity eight, three watered growing days for two beans, spring/summer eligibility and seven days per season. Out-of-season crops pause rather than die. Rain counts as watering; snow does not. Planting consumes one seed through the existing Inventory transaction; harvesting commits output before clearing the plot, so full inventory or a stale event preserves the crop. One synchronous producer owns the calendar and inventory event IDs. No realtime clock, weather probability model, tile grid, fertilizer, regrowth, crop decay, production machines or save/load. The day-night catalog entry is covered only at day-boundary granularity; no intraday schedule or lighting.

Run from repository root:
```bash
godot --path examples/godot/mechanics-lab res://demo/farm_lab.tscn
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_farming.gd
python -m tools.studio_godot_check --godot godot
```

29 new written checks; status pending until CI logs confirm this commit. Existing 137 checks and six scene smokes passed at e15adc298d5523102219c76a730096e7bcf3464a (see GODOT_CI.md). Values and weather rules are illustrative, not playtested.

## Recorded evidence

[Run 46862080521](https://github.com/Pexex/game-studio-pro-max/actions/runs/46862080521) at d135b37935a9540047bf9c0784d682db2e068967 passed all 29 Farming checks, its scene smoke and the full 166-check regression suite. Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Not playtested.
