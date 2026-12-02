# Persistence Kit — Godot 4.3+ candidate

A local single-writer checkpoint store, independent of genre. Each slot uses a bounded JSON envelope with a SHA256 digest of the exact serialized payload, containing schema version and game state. Slot names use lowercase ASCII letters, digits, hyphen and underscore (1–64 characters); directory is trusted caller configuration under user:// with the same segment alphabet. No arbitrary file paths from player input. JSON-compatible values only, bounded depth, node count, collection size, string size and encoded file size (256 KiB). Integers must fit the exact IEEE-754 range; JSON parsing may return floats, so application validators must normalize integral values.

Save validates data, writes and flushes a temporary file in the same directory, reads it back, rotates a valid primary to .bak, then renames the temporary file to primary. If the primary is corrupt but the backup is valid, the backup is preserved. Missing or corrupt primary can recover from the backup. A slot with only corrupt copies is not overwritten silently. Newer schema versions are rejected on load and protected from older-version saves (including valid backups). Temporary files are not treated as committed saves. Missing migrations, invalid migration results and application schema rejection fail without modifying live state or disk. Migration is explicit and in-memory; save again to persist it. Caller supplies trusted synchronous migration and validation callables. A valid primary with unsupported schema does not silently fall back to an older backup.

This is a recoverable rename protocol, not a database transaction or guarantee against power loss: no directory fsync, concurrent writers, filesystem race/symlink protection, authenticated integrity, encryption, anti-cheat, cloud sync or multi-slot UI. Digest detects accidental corruption, not malicious edits. Recovery can lose the latest progress if the primary is corrupt; backup is one prior valid generation. Failed writes may leave a .tmp file. I/O failure injection and crash/power-loss testing remain future work.

The demo composes StoryState, QuestState and Inventory in a small original garden scenario. Visit the neighbor three times, save, reset memory, then load and continue. Version 1 uses chapter; version 2 uses chapter_id and promised. Validation checks consistency of chapter, quest progress, relationship, flag and tokens before reconstructing fresh components. This is an explicit game-specific adapter, not generic serialization of all existing components or the actual Aroeira save format. The demo starts a new local event sequence on restoration; no durable replay ledger or arbitrary quest state restoration. Scene smoke never writes a save; only user action does. Tests use a unique user:// directory and remove their own files.

Run:
```bash
godot --path examples/godot/mechanics-lab res://demo/persistence_lab.tscn
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_persistence.gd
python -m tools.studio_godot_check --godot godot --render-scenes
```

45 written checks, pending CI. Prior baseline: 231 checks, nine OpenGL scene smokes, eight Python runner tests passed at e73ae83f1d4e953c0fcdadb9446bae3eb3556a48.

Additional hardening: readback must match the exact intended payload digest. The reader recognizes future integral schema versions up to 2^53−1 even though this writer only supports versions 1–1000. Six additional checks exercise higher-version protection and an interrupted rename (missing primary, valid backup, uncommitted temporary file). This simulates one interruption state, not actual power-loss durability.

## Recorded evidence

[Run 46865092712](https://github.com/Pexex/game-studio-pro-max/actions/runs/46865092712) at 3d39db2b887dec39cdd4535fef35f3d002454b84: 276/276 GDScript checks, ten OpenGL scene smokes, eight Python runner tests on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated all 29 catalog entries. All 45 Persistence checks and scene smoke passed. Not power-loss tested or playtested.
