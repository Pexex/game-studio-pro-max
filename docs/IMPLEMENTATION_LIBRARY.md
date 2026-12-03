# Mechanics Implementation Library — Godot candidate pack

Five reusable GDScript RefCounted components, a training model, a Control-based interactive demo and a headless test script. Target: Godot 4.3 or newer (compatibility renderer). No external assets, packages, inference APIs, network services or global engine settings. The implementation examples are separate from the engine-neutral pattern catalog.

**Historical initial status: candidate, not executed in Godot. See the current evidence below.** Godot and GDScript linters are unavailable in the authoring container. File and resource references were inspected structurally; runtime parsing, tests, rendering, input and behavior have not been verified. Treat the code as a starting point, not a certified implementation.

## Open and test

From the repository root, use your installed Godot 4 executable (name/path may vary):

```bash
godot --path examples/godot/mechanics-lab --editor
godot --headless --path examples/godot/mechanics-lab --script res://tests/test_mechanics.gd
godot --headless --path examples/godot/mechanics-lab --quit-after 5
godot --path examples/godot/mechanics-lab
```

Run the headless test script and check its exit status and failure messages. The scene smoke command is separate from the component tests. Inspect the visual demo manually. Official CLI documentation: https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html

## Components

| Pattern | Script | Contract |
|---|---|---|
| Health and damage | health.gd | Bounded integer HP; strictly increasing event IDs; reject stale/duplicate events; no implicit revival. |
| Stamina | stamina.gd | All-or-nothing positive cost, bounded recovery. |
| Cooldown | cooldown.gd | Caller-owned monotonic integer tick; exact ready boundary. |
| Aim and charge | charge.gd | Start, advance, bounded charge, single release, cancel; aiming direction intentionally omitted. |
| Round score | round_score.gd | Single-player target score, monotonic events, no post-finish awards. |

The event-ID policy assumes a single ordered producer per target/round. It is not suitable unchanged for concurrent producers or multiplayer; no persistence or replay ledger is implemented. Constructors normalize capacity/duration to positive values; application code should validate designer data separately. Components are mutable local objects, not authorization or security boundaries.

## Demo

Hold Space to charge, release to attack, Esc cancels, R restarts. The training model integrates five components: target HP 100, attacks 20–60 damage, stamina cost 25, recovery 1 per six simulation ticks, cooldown 30 ticks, full charge 60 ticks, three target defeats to finish. At a configured 60 physics ticks/s these are illustrative timing choices, not validated balance. A fresh target follows each defeat until the round ends. No actual character movement, physics collision, multiplayer, mouse aim or save system is included. Keyboard-only demo; remapping and controller support remain future work.

## Reuse

Review the corresponding pattern card, copy the selected component and its contract tests into the intended project, and adapt units, signals, timing, ownership and input. Preserve the existing project's code conventions. Use the metadata in core/library/implementations.json to discover candidates. Do not promote a candidate to engine-verified until its headless checks and manual scene smoke pass in a real Godot runtime. Playtested status additionally needs actual player evidence.

The headless script contains 27 explicit check statements covering component behavior and an integrated round. The integrated round uses illustrative values. These checks are written, **not passed**, until executed. No automatic CI workflow or engine installation is enabled.

The 29 existing Python simulation tests were rerun successfully in a local directory containing the six verified Python source/test files. They do not execute GDScript; all 27 written engine checks are still pending.

## Platformer and Inventory extension

See [Platformer & Inventory Kit](GODOT_PLATFORMER_INVENTORY.md) for four additional candidate components, two demo scenes and 25 new headless check statements. The catalog now contains nine candidate implementations. No Godot tests have been executed.

## Narrative extension

[Godot Narrative Kit](GODOT_NARRATIVE.md): three candidate components, one dialogue demo and 23 written checks. Quest state is not wired into the demo. Thirteen candidate implementations total.

## RPG extension

[Godot RPG Kit](GODOT_RPG.md): three candidate components, one demo and 24 written checks. Fifteen candidate implementations total.

## Card Game extension

[Godot Card Game Kit](GODOT_CARDS.md): four candidate components, one single-player encounter model and demo, 38 written checks. Nineteen candidate implementations total. No engine execution yet.

## Automated validation

See [Godot validation gate](GODOT_CI.md) for the optional public-repository CI and local headless runner. Passing runner unit tests are not evidence that GDScript passed.

## Current evidence and Farming extension

The first CI run [46860394814](https://github.com/Pexex/game-studio-pro-max/actions/runs/46860394814) passed all 137 checks and six scene smoke checks on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64, commit e15adc298d5523102219c76a730096e7bcf3464a. Nineteen existing entries are now headless-verified with that exact evidence; not playtested. Earlier pending statements above describe their original authoring stages. [Farming Kit](GODOT_FARMING.md) adds three candidates, one scene and 29 written checks. New code awaits CI. Total: 22 entries, seven scenes, 166 written checks.

## Sports extension

[Run 46862080521](https://github.com/Pexex/game-studio-pro-max/actions/runs/46862080521) passed 166/166 checks and seven scene smokes on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64, commit d135b37935a9540047bf9c0784d682db2e068967. All 22 previous entries now have that headless evidence. [Sports Kit](GODOT_SPORTS.md) adds two candidate components, a 3D training scene and 28 written checks, including Simulation Lab numerical parity. Total: 24 entries, eight scenes, 194 written checks. New CI pending.

## Strategy extension

Corrected run https://github.com/Pexex/game-studio-pro-max/actions/runs/46863513994 at 1bf8e3c455d13fa6afa9a8a316ab093988306894: 194/194 checks, eight OpenGL scene smokes, eight Python runner tests; 24 existing entries updated with evidence. [Strategy Kit](GODOT_STRATEGY.md) adds four catalog entries (three new scripts and reused Card Costs), one scene and 37 written checks. Total 28 entries, nine scenes, 231 checks. New code awaits CI.

## Persistence extension

[Run 46863789783](https://github.com/Pexex/game-studio-pro-max/actions/runs/46863789783) at e73ae83f1d4e953c0fcdadb9446bae3eb3556a48: 231/231 checks, nine OpenGL scene smokes, eight Python runner tests on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated evidence for all 28 existing catalog entries. [Persistence Kit](GODOT_PERSISTENCE.md) adds one reusable save store, one narrative integration scene and 45 written checks. Total: 29 catalog entries (28 distinct component scripts), ten scenes, 276 checks. New code awaits CI.

Persistence hardening adds exact digest readback and six checks for future-version protection and simulated interrupted rename recovery.

## Integration Kit

[Run 46865092712](https://github.com/Pexex/game-studio-pro-max/actions/runs/46865092712) at 3d39db2b887dec39cdd4535fef35f3d002454b84: 276/276 GDScript checks, ten OpenGL scene smokes, eight Python runner tests on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated all 29 catalog entries. [Integration Kit](INTEGRATION_KIT.md) adds a read-only Python planning CLI, historical runtime fingerprint manifest and thirteen written Python tests. No new GDScript components. All 29 entries retain their reference evidence; integration into another project remains unverified.
