# Platformer & Inventory Kit — Godot candidates

Four new GDScript components target Godot 4.3+, inside the existing mechanics-lab project. All are **candidate-unexecuted**. The engine is unavailable in the authoring environment. No GDScript parsing, runtime, input or rendering is claimed.

## Platformer
- jump_window.gd: monotonic integer physics ticks; inclusive coyote and buffer windows; consume press and ground eligibility on success. At the configured 60 Hz, six ticks are 100 ms. Contact is observed from the previous physics movement; tune in the real engine.
- platform_controller.gd: acceleration, horizontal movement, gravity, jump impulse and fall reset. Uses CharacterBody2D and move_and_slide without multiplying velocity by delta a second time. Demo uses default ui_left/ui_right/ui_accept actions. No dash, moving platform tuning, variable jump height or controller remapping yet.

## Inventory
- inventory.gd: unit capacity, integer quantities, validate and commit remove/add transactions atomically in local memory. Snapshot returns a copy. Strictly increasing successful event IDs, failed transactions do not consume an ID. No slots, weight, item instances, multiplayer or persistence.
- recipe.gd: instant transformation of ingredients into outputs through the same transaction. Unlocks, stations and timed jobs remain caller responsibilities.

## Run candidate demos and checks
From repo root:

```bash
godot --path examples/godot/mechanics-lab res://demo/platformer.tscn
godot --path examples/godot/mechanics-lab res://demo/inventory_lab.tscn
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_platformer_inventory.gd
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_mechanics.gd
```

25 new explicit checks cover coyote and buffer expiry, duplicate ticks, inventory capacity, atomicity, stale events, invalid quantities, crafting and snapshot isolation. They do not exercise actual CharacterBody2D collision or scene rendering; those require a real Godot smoke test and manual verification. Existing 27 checks remain pending as well. To verify the platformer, walk off an edge and jump within/outside the grace window, press jump before landing, attempt a second airborne jump, fall and respawn. For inventory, fill capacity, craft, discard and reset. Values are illustrative, not validated balance.

References: https://docs.godotengine.org/en/4.3/tutorials/physics/using_character_body_2d.html and https://docs.godotengine.org/en/4.3/classes/class_dictionary.html .
