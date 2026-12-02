# Sports Kit — Godot 4.3+ candidates

Two new reusable components: analytic 3D projectile flight (SI units, Y up, Z forward), and first-contact classification for a rectangular training court. Reuses Charge and RoundScore in a keyboard-controlled 3D training scene. Arrows change azimuth/elevation, hold/release Space to charge and hit, R resets. The model scores one point for an in-court landing, five points complete training. The scene has a static camera, primitive meshes and a moving ball; no player avatar, opponent or rally.

The illustrative court is 8 x 16 m with a 1.7 m net, origin (0, 2, -5), launch speed 6–20 m/s. These are not a certified beach tennis rule set. The net is an analytic plane, not a rigid body; a point mass touching the net is a fault, crossing outside its width is a fault, a landing exactly on the boundary is in (floating-point precision applies). Flight stops on net contact or ground. Rebound velocity is an independent idealized helper, not applied in the training scene. No drag, spin, wind, ball radius, racket contact, sand response, player movement, official scoring, multiplayer, or calibrated physics. Input/rendering still need manual playtest.

Simulation Lab parity fixture: speed 15 m/s, elevation 15 degrees, origin height 2 m, gravity 9.81, net distance 8 m and height 1.7 m. Python reference: flight about 1.147 s, range 16.619 m, clearance 0.948 m. GDScript checks these within tolerances. This is a shared numerical reference, not a runtime Python dependency or proof of real-world accuracy.

Run:
```bash
godot --path examples/godot/mechanics-lab res://demo/sports_lab.tscn
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_sports.gd
python -m tools.studio_godot_check --godot godot
```

28 new written checks, pending CI. Existing 166 checks and seven scene smokes passed at d135b37935a9540047bf9c0784d682db2e068967. 

## Validation correction

Run 46862655750 at e88da1b3af92941be3329df65dc413ec0b1f66a7: 28/28 Sports checks passed, but the Sports scene smoke failed with seven null mesh errors in the dummy renderer. Changed primitive material assignment and introduced real OpenGL scene smoke validation; see GODOT_CI.md. New run pending. Do not mark the Sports scene verified until it passes.

## Corrected CI evidence

Corrected run https://github.com/Pexex/game-studio-pro-max/actions/runs/46863513994 at 1bf8e3c455d13fa6afa9a8a316ab093988306894: 194/194 checks, eight OpenGL scene smokes, eight Python runner tests; 24 existing entries updated with evidence. No manual visual/input or playtest evidence.
