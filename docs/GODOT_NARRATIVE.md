# Narrative Kit (Godot 4.3+ candidate)

Three components: story flags and bounded relationships (-100 to 100), quest lifecycle with monotonic progress events, and branching dialogue with conditional choices and atomic flag/relationship effects. The example uses original fictional garden dialogue authored as a GDScript dictionary. It is not a JSON importer or a visual editor.

Run from repository root:
```bash
godot --path examples/godot/mechanics-lab res://demo/narrative_lab.tscn
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_narrative.gd
```

The demo shows dialogue and relationships; quests are independently exercised by the written test script, not wired into the scene. Dialogue configuration rejects dangling destinations and duplicate choice IDs within a node. Cycles are allowed; expected-node checks reject stale choices across distinct nodes, but not replay of a self-loop or a revisited node. Use a revision token for asynchronous or multiplayer input. No save/load, localization, quest rewards, faction systems, editor or external JSON loader. Data is trusted local author data. 23 explicit check statements are written, not executed. Engine unavailable; parsing and behavior remain unverified.
