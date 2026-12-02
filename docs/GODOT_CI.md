# Godot validation gate

The optional GitHub Actions workflow uses a standard Ubuntu runner only when the repository is public. No secrets, paid runners, artifacts, cache uploads, inference calls or publish/deploy permissions. GitHub's current policy includes standard runners in public repositories at no charge: https://docs.github.com/en/actions/concepts/billing-and-usage . If visibility changes to private, this job skips instead of consuming private runner minutes. A skipped job is not evidence of validation. No repository settings or branch protection are changed.

Godot 4.3 stable is selected as the minimum compatibility target already claimed by the candidates, not a recommendation to ship an unsupported engine. The workflow downloads the exact release archive and checks it against the official release SHA512 manifest. This protects against download corruption; the manifest is fetched from the same release, not an independently pinned signature. Checkout is pinned to the v4.2.2 commit and credentials are not persisted. Future work: test a currently supported Godot version as well.

The standard-library Python runner discovers test_*.gd scripts and demo/*.tscn scenes in the Mechanics Lab. It performs editor import, runs each suite separately, requires its exact written check count and zero reported failures, rejects nonzero exits or printed engine/script errors, and opens each scene headlessly for 30 frames. Each subprocess has a 90-second timeout; the job is capped at 25 minutes. The count convention is one unconditional check(...) statement per check, as used in the current suites; future looped/conditional checks require updating this convention. Smoke checks do not validate visual quality or player input.

Local usage (no GitHub account or cloud service required): `python -m tools.studio_godot_check --godot /path/to/godot`. On Windows pass the path to the console executable. Requires Python and a locally installed Godot; it will not install the engine.

The six Python unit tests for the runner passed locally with simulated output and a mocked runner. They do not exercise the engine. All 137 Godot checks and six scene smoke checks remain unverified until a real workflow or local run produces successful logs for a specific commit. A passing run does not replace manual editor/input review or playtests. Keep catalog status candidate-unexecuted until actual evidence is recorded; future status should identify the engine version, platform, commit and exact validation coverage.

## Recorded run

[Run 46860394814](https://github.com/Pexex/game-studio-pro-max/actions/runs/46860394814), commit e15adc298d5523102219c76a730096e7bcf3464a, completed successfully on Ubuntu 24.04 x86_64 with Godot 4.3.stable.official.77dcf97d8. All 137 checks in five suites, six scene smokes and six Python runner tests passed. The earlier pending statement is superseded for this exact baseline. Catalog status headless-verified records only that evidence, not full compatibility or playtests. Farming extension awaits its own run.

Second run [46862080521](https://github.com/Pexex/game-studio-pro-max/actions/runs/46862080521), commit d135b37935a9540047bf9c0784d682db2e068967, passed 166 checks, seven scenes and six Python runner tests. Sports extension pending.

## Rendering gate correction

Run [46862655750](https://github.com/Pexex/game-studio-pro-max/actions/runs/46862655750) at e88da1b3af92941be3329df65dc413ec0b1f66a7 passed 194/194 GDScript checks but failed the Sports scene smoke: seven null mesh errors in the Godot dummy rendering backend (mesh_get_surface_count). This is not a passing CI run. The correction assigns materials directly to primitive meshes before assigning the mesh to its instance, rather than using material_override. It also adds --render-scenes: editor import and test scripts remain headless, but all scene smoke checks use actual OpenGL compatibility rendering on a virtual X display (Xvfb, Mesa software rendering). The runner requires the OpenGL banner and still rejects every logged ERROR, script error, parse error or nonzero exit. No error suppression. CI requires xvfb-run and xauth from the standard runner; if unavailable, it fails. Local default remains headless; use --render-scenes on a desktop or under xvfb-run. This is a smoke test, not a visual quality or input test. Eight runner unit tests are now defined, including render command and banner/error cases; execution pending. Correction awaits CI.

## Corrected CI evidence

Corrected run https://github.com/Pexex/game-studio-pro-max/actions/runs/46863513994 at 1bf8e3c455d13fa6afa9a8a316ab093988306894: 194/194 checks, eight OpenGL scene smokes, eight Python runner tests; 24 existing entries updated with evidence. No manual visual/input or playtest evidence.

## Strategy baseline

[Run 46863789783](https://github.com/Pexex/game-studio-pro-max/actions/runs/46863789783) at e73ae83f1d4e953c0fcdadb9446bae3eb3556a48: 231/231 checks, nine OpenGL scene smokes, eight Python runner tests on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated evidence for all 28 existing catalog entries. VSync warnings under Xvfb do not invalidate the successful smoke checks. Persistence extension pending.

## Persistence baseline and planner gate

[Run 46865092712](https://github.com/Pexex/game-studio-pro-max/actions/runs/46865092712) at 3d39db2b887dec39cdd4535fef35f3d002454b84: 276/276 GDScript checks, ten OpenGL scene smokes, eight Python runner tests on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated all 29 catalog entries. The planner's thirteen Python tests now run before the engine install. The baseline manifest is historical, not automatically promoted by a passing CI. Update evidence only after checking the actual successful run and source tree.

## Integration verification and release gate

[Run 46866831525](https://github.com/Pexex/game-studio-pro-max/actions/runs/46866831525) at `2feede06788bae62c32b541616bb15934b08180a`: 13/13 Integration Kit Python tests, 8/8 validation runner tests, 276/276 GDScript checks, editor import and ten OpenGL scene smoke checks passed on official Godot 4.3, Ubuntu 24.04 x86_64.
CI now runs the complete Python unittest discovery before installing Godot. Historical evidence stays tied to its original successful commit. No new engine compatibility claim.
