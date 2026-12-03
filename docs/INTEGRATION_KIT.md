# Integration Kit — read-only Godot planning

[Run 46865092712](https://github.com/Pexex/game-studio-pro-max/actions/runs/46865092712) at 3d39db2b887dec39cdd4535fef35f3d002454b84: 276/276 GDScript checks, ten OpenGL scene smokes, eight Python runner tests on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated all 29 catalog entries.

The planner composes explicit mechanics, genres and styles using the existing reference dependency graph and review tensions. It resolves catalog implementation entries, deduplicates shared scripts, discovers literal preload/load and scene resource references transitively, and lists original regression commands and reference demos. The output is a proposal with no authorization; it never copies files, installs packages, writes tasks or runs the engine.

Evidence is deliberately conservative: core/library/godot_evidence.json records 64 exact Git blob SHA-1 IDs for the runtime sources, scenes, resources and project configuration at the successful CI commit, plus exact catalog mappings and baseline metadata. The local tool checks byte equality and new runtime files, not a remote attestation. A changed runtime file invalidates the whole baseline; a mismatched entry becomes candidate. The digest is for version identity, not security. Generated hidden caches and UID files are ignored. Only .gd, .tscn, .tres and .godot are supported; new asset types need an explicit extension. Dynamic references and project-specific architecture are not resolved. The baseline is not a guarantee of portability or actual playability.

## Pilot proposals (not changes to the real games)

Aroeira-like narrative:
```bash
python -m tools.studio_integrate --genre narrative-adventure --mechanic inventory --style story-driven --format markdown
```
Expected: five verified reference mechanics (dialogue, quests, relationships, inventory, checkpoints); tutorial-feedback pattern only. Review save schema, dialogue replay, quest rewards and actual game architecture.

Beach tennis-like sports:
```bash
python -m tools.studio_integrate --genre sports-simulator --mechanic projectile-ballistics --style simulation --format markdown
```
Expected: five verified reference mechanics, two pattern-only (camera-follow and tutorial-feedback). Movement is a 2D platform controller, collision-response is court classification, ballistics is simplified. These are NOT ready-to-use 3D sports movement/collision. Build project-specific movement, contact, camera and input, then calibrate against real play.

Default adds reference dependencies unless explicitly excluded. Use --no-dependencies to keep selection literal. JSON is default for agents. Markdown is a compact human review. Shared component paths and full reference test dependencies are separated from source candidates. All tests remain reference-lab tests until adapted to the target.

## Validation
```bash
python -m unittest discover -s tests -p test_studio_integrate.py -v
```
Thirteen tests defined, including actual catalog pilot plans, byte mismatch, new resource, deduplication, exclusions, literal resource closure, candidate status and path rejection. [Run 46866831525](https://github.com/Pexex/game-studio-pro-max/actions/runs/46866831525) at `2feede06788bae62c32b541616bb15934b08180a`: 13/13 Integration Kit Python tests, 8/8 validation runner tests, 276/276 GDScript checks, editor import and ten OpenGL scene smoke checks passed on official Godot 4.3, Ubuntu 24.04 x86_64. No actual pilot repository inspected or changed.

The scanner ignores ordinary path strings (including intentionally invalid test fixtures), but rejects missing literal preload/load targets. It is not a parser. Exact byte checks may mark CRLF-converted Windows checkouts stale; use the original Git bytes for reference evidence.

See [Pilot protocol](PILOT_PROTOCOL.md) for controlled evaluation in a private game checkout.
