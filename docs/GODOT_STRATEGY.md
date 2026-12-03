# Strategy Kit — Godot 4.3+ candidates

Three new reusable components plus reuse of Card Costs as an action-point budget. Tactical Grid uses deterministic cardinal BFS with uniform movement cost, bounded 32 x 32 grid, walls and occupied cells. Path includes both endpoints; movement costs path length minus one. Empty path means invalid or unreachable. Grid Visibility uses conservative integer supercover between cell centers; either adjacent wall blocks diagonal corner crossing. This covers binary line of sight, not partial cover, fog or unit occlusion. Turn Cycle follows a fixed roster and increasing serial, with round wrap; initiative sorting and roster removal are caller responsibilities. Card Costs refills four AP once per increasing turn, with atomic payment.

The 8 x 6 local hotseat demo has two units with three HP, four AP per turn, one AP per movement step, two AP per attack, Manhattan range three and binary wall visibility. Click an affordable destination to move, click opponent to attack, End turn passes control. A revision rejects stale actions within the same model; restarting creates a new model, not a persistent session. No AI, weighted terrain, diagonal movement, animation, damage modifiers, initiative calculation, partial cover, network or persistence. Public model fields assume one trusted synchronous owner.

Run from repository root:
```bash
godot --path examples/godot/mechanics-lab res://demo/strategy_lab.tscn
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_strategy.gd
python -m tools.studio_godot_check --godot godot --render-scenes
```

37 written checks, pending engine CI. Four catalog entries, three new scripts and one reused script. 

## Recorded evidence

[Run 46863789783](https://github.com/Pexex/game-studio-pro-max/actions/runs/46863789783) at e73ae83f1d4e953c0fcdadb9446bae3eb3556a48: 231/231 checks, nine OpenGL scene smokes, eight Python runner tests on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated evidence for all 28 existing catalog entries. All 37 Strategy checks and its OpenGL scene smoke passed. Not playtested.
