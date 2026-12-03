# Local validation — 2026-12-01

Python 3.13, Linux, standard library unittest. GitHub DNS unavailable in the test container. The following files were reproduced locally and verified against the Git blob hashes in the PR tree:

| File | Git blob |
|---|---|
| tools/studio_tasks.py | c395e52c4432bfab0a555638f9d32c9ebbb33302 |
| tests/test_studio_tasks.py | 2d57f49a5436ea4f5eb334041ac2a9f070fc3d5d |
| tests/test_studio_scheduler.py | 799883081257bb996a7ceeeb49684bf99f2ae2e1 |
| tools/studio_checkpoint.py | 9ccf5037154fb02131749abc912fd2e1564b86a8 |
| tests/test_studio_checkpoint.py | a3e6fe0c6ff9f163797f31f33922628774c63e9e |
| tools/studio_context.py | 8b57d0bd441904fd8047f7d085e3e3911c3b8676 |
| tests/test_studio_context.py | d7281706a790054c5993aa1ca2dc1eee8f8e30d6 |
| tools/studio_pack.py | 1eb2258765cd97060665bc15d8f64aa59553daea |
| tests/test_studio_pack.py | 0e551605ec3e05e87ffec48f50aa25abb12f3ccb |
| tools/benchmark_context.py | 14b9fd64a16da910681854c46ee6254253904df5 |

Results: task lifecycle 7/7, scheduler 8/8, checkpoint 7/7, context search 4/4, context pack 8/8. Total: **34/34** local tests passed on blob-matched Python sources. The full repository checkout, director tests, real catalog against every shipped skill, native client integration, Windows/macOS and actual token benchmarks remain unverified.

Synthetic benchmark: 114795 baseline context characters, 8835 selected context characters, 92.30% reduction and 5/5 preselected markers present. This is a controlled manually curated fixture, not a real-world model or cost evaluation.

Reproduce with `python -m unittest discover -s tests -v` and `python -m tools.benchmark_context` from a complete checkout.

## Native installer validation

Seven new fixture-based tests passed on Linux / Python 3.13.5 (`python -m unittest discover -s tests -v`, isolated installer test directory). Git blob hashes of local files match published files:

- `tools/studio_install.py`: `740013a77c08eaf80be9c860eadc88c4ae02ceba`
- `tests/test_studio_install.py`: `5c9c5b38787b5e4cce306e31564b5d7bb67d7670`

The seven tests cover TOML parsing, selected skill copying, dry-run, idempotence, conflict protection, opt-in write guidance/tools, QA advisory defaults, invalid roles, symlink checks and conservative executable detection. Existing tests were not rerun in this phase. No Codex, Claude or Ollama executable is installed in the local test environment. Native execution, Windows/macOS and full checkout integration remain unverified. Configuration format was checked against current official docs; no actual model call occurred.

## Scope change
The experimental local inference adapter and its tests are excluded from the proposed merge. Executable detection is limited to Codex and Claude. The earlier seven installer fixture tests are historical validation of the previous installer blob; the one-line detection change has not been rerun. No new test success is claimed. The full repository and native host execution remain pending.

## Antigravity installer validation

Eleven installer fixture tests passed locally (seven existing, four new). Tested Git blob hashes: `tools/studio_install.py` ea07f5ee5c8ceaa4810d2319fc3cef210614c78c; `tests/test_studio_install.py` 090041bcccd4e94fae8fb8a877ad168c72e174f9. Tests cover native configuration, common skills across all clients, no-overwrite and detection scope, along with the existing installer regression tests. Full checkout unavailable because GitHub DNS fails in the local container; no live native client test or inference call was performed.

## Studio MCP Hub validation — 2026-12-01

Linux / Python 3.13.5: `python -m unittest discover -s tests -v` in a local copy of the relevant modules ran **42 tests, 42 passed** (7 lifecycle, 8 scheduler, 7 checkpoint, 4 context search, 8 context pack, 8 MCP). All 11 Python source/test blobs for these tests matched the published Git tree. New files: `tools/studio_mcp.py` `2fa7c08c0cbf2cbaffd379a5a07ea3101dee43ec`; `tests/test_studio_mcp.py` `1799a9a13c94b107c2c11e9dd422b1dfd72752b1`. MCP tests use temporary fixtures and cover initialization, tool discovery, task queue, context packing, checkpoint freshness, project isolation, symlink rejection, invalid arguments, message limits, and a real subprocess JSON-RPC stdio exchange. Installer tests, director tests and live native clients were not part of this run. This is not a complete MCP conformance certification, operating-system sandbox, or test of any model inference. No model calls occurred.

## Plugin registry validation — 2026-12-01

Linux, Python 3.13.5: the local regression directory ran 49 tests successfully, including seven new registry tests and the previous 42 task/context/checkpoint/MCP tests. The two new published blobs matched the tested local files: `tools/studio_plugins.py` `4601e14c63dbe1ba83b966470eabb5af067f7829`; `tests/test_studio_plugins.py` `6aec977b123391a1dd5f7963e6da79c245b09e52`. Doctor found Git, SQLite FTS5, ripgrep, Inkscape and Playwright in the local test environment. Presence does not establish working integrations. Full checkout, director/installer tests in this run, Windows/macOS, actual external plugin invocations and live AI clients remain outside this validation.

## Advanced game design expansion

Structural review of the new registry and director route table: 41 role records, 40 skills, 26 routes and 14 specialized contracts. All role and skill paths referenced by the registry and route table resolved in the prospective Git tree. The 49 existing local regression tests passed again (task lifecycle, scheduler, checkpoints, search, context packs, MCP and plugin registry). Their source and test blob hashes are unchanged from the preceding validated commits. This run does not execute the changed director or assess the effectiveness of the new skills, native agent behavior or the installer against the full expanded tree. Full checkout and native integration remain pending.

## Professional role specialization — 2026-12-01

All 41 role contracts now have role-specific guidance. Structural validation against the prospective Git tree resolved every registry role, reporting-line ID, recommended skill and route skill. The 45 explicit routes cover all 40 roles other than the coordinating Studio Director.

Python 3.13.5 / Linux: three separate local runs passed (49 prior regression tests, 11 installer fixture tests, 5 director tests), totaling 65 passed tests. The director suite used a metadata-only registry fixture mirroring published role IDs and departments plus placeholder Markdown files, because a complete GitHub checkout still fails DNS resolution. It exercised all 45 routes, verified distinct QA reviewer selection and checked coverage of all non-coordinator roles. The changed Python source and tests have Git blobs:

- `tools/studio_director.py`: `e0a38ade104fdc0919e9bdf37ad85fb4c402425e`
- `tests/test_studio_director.py`: `84117b1cb20aacc6544bc874b5e3d3db619d284a`

The 13 previous regression source/test blobs and two installer blobs remain unchanged and matched their local hashes. Structural checks are not a behavioral evaluation of agent prompts. Full checkout, end-to-end installation with actual expanded contracts, real client execution, permissions and skill efficacy remain pending. No model inference was performed.

## Mechanics library and genre templates — 2026-12-01

Published 24 engine-neutral Markdown mechanic cards, eight genre templates, indexes, a reusable contribution template and JSON catalog. Structural checks verified 24 unique mechanics and eight genre entries, paths, all referenced route IDs, roles and skills, and optional mechanic references. Related mechanic references were checked at generation. Starting teams and optional mechanic ownership were reviewed; templates explicitly flag additional specialists when needed. No engine implementation or playtest evidence is claimed.

Re-executed 49 infrastructure regression tests, 11 installer tests and five director tests in the existing three local test directories: all 65 passed. All 17 local source/test Git blobs matched the published tree. Director tests still use metadata/placeholder fixtures, not a complete checkout. No new Python runtime modules were introduced. No real native clients, game engine tests or full repository checkout were executed.

## Mechanics Composer validation — 2026-12-01

Eight new unit tests passed in an isolated local directory (`python -m unittest discover -s tests -v`). The published blobs match the tested files: `tools/studio_composer.py` `9ec920c9378d56d786b1448c60226517a133aca1`; `tests/test_studio_composer.py` `ab76cc0464ed1397dae5bb3c713e39bda474f0a8`. Tests use a small fixture catalog and mocked dependency rules for cycle/transitive checks. Separately checked all four dependency edges, ten pairwise rules and all 24 catalog route references against the actual published catalog and route table. Previous 65 tests were not rerun during this stage. Full checkout CLI, native clients, engine implementations, balance and playtest efficacy remain unverified. No model calls occurred.

## Expanded game design library — 2026-12-01

Published 49 additional mechanic patterns (73 total), 24 additional genre presets (32 total) and 16 independent experience-style references. The catalog extends the original Composer rules to 19 reference dependency edges and 34 pairwise review prompts. Structural checks on the proposed Git tree verified unique mechanic/genre IDs, pattern paths, related pattern references for new cards, role and skill references, rule IDs and an acyclic dependency graph. A separate catalog-only closure check covered all 32 genre presets. This is not runtime validation of the full catalog.

Executed 13 Composer unit tests locally: the eight existing tests and five new fixture tests of catalog-provided rules, including dependency expansion, explicit exclusion, duplicate and unknown dependency refusal, and cycles across rule sources. All 13 passed. The three tested Git blobs match the published files:

- `tools/studio_composer.py`: `05127fae0c63275074073b0fd0abb64c003d8eb4`
- `tests/test_studio_composer.py`: `ab76cc0464ed1397dae5bb3c713e39bda474f0a8`
- `tests/test_studio_composer_catalog.py`: `22dcadf9c568b31f017910013252a83182b7eda1`

Other prior suites were not rerun in this phase. The tests exercise fixture catalogs, not actual game behavior or real engine integrations. Styles are advisory documents rather than executable Composer overlays. No model calls occurred.

## Game Design Atlas and Hybrid Composer — 2026-12-01

Python 3.13, Linux, local fixture directory: `python -m unittest discover -s tests -v` ran 23 tests, all passed in this directory (13 existing Composer tests, five Atlas tests and five Hybrid tests). Six Python blobs matched the published Git tree:

- tools/studio_composer.py: 3f6ef7683a2b4d13bbfa5e86042900aac4d72228
- tools/studio_atlas.py: 7555a9843183482a724e04b0bb7b707db04092eb
- tests/test_studio_atlas.py: fbc200510d118553eb30c75aeee3234611b96b40
- tests/test_studio_hybrid.py: afb29ac550d323e3c123298eb1a888526f9bc82a
- tests/test_studio_composer.py: ab76cc0464ed1397dae5bb3c713e39bda474f0a8
- tests/test_studio_composer_catalog.py: 22dcadf9c568b31f017910013252a83182b7eda1

Separately inspected the published catalog: 73 mechanics, 32 genres, 16 styles; all five style prompt pairs refer to existing style IDs. Independent catalog-level union and dependency closure examples: cozy-farming + narrative-adventure: 11 selected, 12 after closure; roguelike + deckbuilder: 11 selected and 11 after closure; sports-simulator + racing: eight selected and eight after closure. These were structural computations against actual catalog metadata, not execution of the Python CLI on a full checkout.

GitHub DNS resolution still prevents local cloning. The broader 65 tests were not rerun in this phase. No native agent, game-engine, actual playtest, MCP Atlas integration or real token-savings benchmark was executed. No model inference occurred.

## Anti-patterns and Simulation Lab — 2026-12-01

Eight simulation unit tests passed in an isolated Linux Python directory; tested Git blobs: `tools/studio_simulate.py` e5256bafc18700912d46ee5604021843e6e39715, `tests/test_studio_simulate.py` 78f75be62fac37bbd009db8b7af0d81a7534ad78. Executed combat CLI against example values (100 HP, 30 damage, 5 flat armor, 500 ms interval), producing 25 damage, four hits and 1,500 ms. Unit tests cover zero damage, first-hit timing, bounded stamina, resource conservation, rejected actions, skipped expenses, invalid inputs and deterministic output. Sixteen anti-pattern cards' mechanic IDs were checked against the real published catalog. No automatic diagnosis, Atlas integration or game-engine simulation; no prior suites rerun in this phase. Full repository/native clients and real playtests remain unverified.

## Advanced Simulation Lab

Linux, Python 3.13.5: 18 tests passed in the local simulation directory using python -m unittest discover -s tests -v (eight previous tests plus ten new). Local source/test Git blob hashes verified against published files:
- tools/studio_simulate.py: e5256bafc18700912d46ee5604021843e6e39715
- tests/test_studio_simulate.py: 78f75be62fac37bbd009db8b7af0d81a7534ad78
- tools/studio_experiments.py: bd2968fa4064e1b950318ee6920699a7b048a8c2
- tests/test_studio_experiments.py: 687d170b15778b304e05f693292ec74f10db26d8

Executed loot CLI sweep with 1,000 sessions, 20 draws each, 5% base target chance, seed 42 and pity values 0, 10 and 20: observed success 65.4%, 100% and 100%; target drops 1006, 2258 and 1352. Mathematical success probabilities: 64.1514%, 100%, 100%. The model is not player evidence. Other suites, full checkout and native clients were not executed in this stage. No inference calls.

## Advanced Combat & Physics Lab

Linux / Python 3.13.5: `python -m unittest discover -s tests -v` in the local simulation directory ran 29 tests, all passed (18 regression plus 11 new). Six code/test hashes matched the published tree. New source: tools/studio_combat_physics.py 1a8ae5dc41da6790d7b2c7b462b81380add677f1; tests/test_studio_combat_physics.py d3ca1477bc18bfa6e4424bc0db91e9f732bd2a48. Prior four simulation blobs unchanged. Ran the compare and projectile CLI examples; numerical outputs and assumptions are documented in COMBAT_PHYSICS_LAB.md. Combat tests cover mitigation, critical multiplier, censored sessions, seeds, comparison and input bounds. Physics tests cover analytic 45-degree trajectory, net checks, downward launch, rebound and invalid/nonfinite input. Other suites not rerun; no full checkout, game-engine, native client or actual sports/playtest validation. No inference API calls.

## Godot implementation candidate pack

Authored five Godot 4.3+ component candidates, a training model, a Control-based demo scene and a headless test script with 27 explicit check statements. Structural validation confirmed the five mechanic IDs against the published catalog and resource references against the new file set. The Godot executable and GDScript linter are unavailable locally; no GDScript parsing, runtime checks, scene rendering, input smoke or playtests were executed. No claim of passed engine tests. No changes to existing Python runtime modules or inference calls.

Re-ran the existing 29 Python simulation tests in the local simulation directory: all passed. All six code/test hashes matched the unchanged blobs in this development tree. This does not validate the new GDScript code. Other suites were not rerun.

## Platformer and Inventory candidate extension

Added four scripts, two demo scenes and 25 explicit headless check statements. Verified mechanic IDs and all new res:// references against the prospective file tree. Engine unavailable: no Godot parsing, test execution, collision, or rendering evidence. Existing Python suites not rerun; no changes to Python modules. All nine implementation entries remain candidate-unexecuted. No new dependency or inference API.

## Narrative candidate extension

Three components, original example graph, dialogue scene and 23 written checks. Catalog IDs and resource references checked structurally. No engine or Python tests executed in this stage. All thirteen implementations remain candidate-unexecuted.

## RPG candidate extension

Three components, one demo and 24 written checks. Catalog IDs and resource paths checked structurally; no engine or Python tests executed. All fifteen candidates remain unexecuted.

## Card Game candidate extension

Four components, encounter model, scene and 38 explicit written checks. Mechanic IDs, unique catalog entries and resource paths checked structurally. No Godot executable or GDScript linter available; no engine or Python tests executed in this stage. All nineteen candidates remain unexecuted.

## Godot validation infrastructure

Executed six Python runner tests locally (six passed, Python standard library). Source/test blobs verified against local hashes. Added optional public-repository workflow for official Godot 4.3, editor import, five GDScript suites (137 written checks), six scene smoke checks. No Godot runtime locally; CI result pending. No existing Python suites rerun for this change.

## First engine CI and Farming extension

Run [46860394814](https://github.com/Pexex/game-studio-pro-max/actions/runs/46860394814) at e15adc298d5523102219c76a730096e7bcf3464a: official Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64; six Python runner tests, editor import, five GDScript suites (137/137 checks), six 30-frame scene smoke checks, all successful. Recorded evidence in the 19 existing catalog entries. No manual rendering/input or playtest evidence. Added three Farming candidates, one scene and 29 written checks; structural references checked; new CI pending.

## Farming CI and Sports extension

[Run 46862080521](https://github.com/Pexex/game-studio-pro-max/actions/runs/46862080521) at d135b37935a9540047bf9c0784d682db2e068967: six Python runner tests, editor import, six GDScript suites (166/166 checks), seven scene smokes passed on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated evidence for all 22 existing entries. Added two Sports candidates and 28 checks; structural references checked, new CI pending. No manual playtest or real-world calibration.

## Sports CI failure and correction

Run 46862655750 at e88da1b3af92941be3329df65dc413ec0b1f66a7: all 194 checks passed, but sports_lab.tscn failed (dummy mesh_get_surface_count null errors). Corrected primitive material assignment and introduced real OpenGL scene smoke checks with Xvfb and software Mesa; headless tests and strict error gate retained. Eight Python runner tests defined. New CI pending; no manual playtest.

## Strategy extension

Corrected run https://github.com/Pexex/game-studio-pro-max/actions/runs/46863513994 at 1bf8e3c455d13fa6afa9a8a316ab093988306894: 194/194 checks, eight OpenGL scene smokes, eight Python runner tests; 24 existing entries updated with evidence. Added 37 Strategy checks and one scene. Structural references checked. No engine result for new code or manual playtest.

## Strategy CI and Persistence extension

[Run 46863789783](https://github.com/Pexex/game-studio-pro-max/actions/runs/46863789783) at e73ae83f1d4e953c0fcdadb9446bae3eb3556a48: 231/231 checks, nine OpenGL scene smokes, eight Python runner tests on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated evidence for all 28 existing catalog entries. Added 45 Persistence checks and one scene; structural references checked. No engine result for new code, fault-injection/crash testing or manual playtest. Virtual display VSync warnings observed in successful prior run; no engine errors in actual suites/scenes.

Six additional Persistence checks cover future schema beyond writer range and simulated interrupted rename recovery. New CI pending; not real power-loss testing.

## Persistence baseline and Integration Kit

[Run 46865092712](https://github.com/Pexex/game-studio-pro-max/actions/runs/46865092712) at 3d39db2b887dec39cdd4535fef35f3d002454b84: 276/276 GDScript checks, ten OpenGL scene smokes, eight Python runner tests on Godot 4.3.stable.official.77dcf97d8, Ubuntu 24.04 x86_64. Updated all 29 catalog entries. Recorded 64 runtime blob fingerprints from the successful commit tree. Thirteen new Python planner tests defined; CI pending. No actual pilot integration or manual playtest.

## Integration Kit verification and release gate

[Run 46866831525](https://github.com/Pexex/game-studio-pro-max/actions/runs/46866831525) at `2feede06788bae62c32b541616bb15934b08180a`: 13/13 Integration Kit Python tests, 8/8 validation runner tests, 276/276 GDScript checks, editor import and ten OpenGL scene smoke checks passed on official Godot 4.3, Ubuntu 24.04 x86_64.
The full Python suite is now requested by CI, not yet recorded as passing at the new head. Reference-lab verification does not certify native host integration, supported Godot versions or real-project playability.

## MCP design library extension (validation deferred)

Four read-only tools added to the six-tool baseline. Atlas metadata, paginated composition and Godot integration proposals, and bounded reference-by-ID reads. Proposal and document digests support consistency checks across pages. Existing tool-count assertion updated for the new public interface; no new test suite or manual execution performed. Commit requests CI skip; historical evidence remains tied to earlier commits. No real game modified.

## Native model catalog discovery (candidate, validation deferred)

Added opt-in Codex metadata-only stdio discovery, operator picker import, one-hour snapshot freshness, separate authorized policy intersection, optional MCP startup binding and director guidance. No subprocess, model query, inference or new test executed during development. No change to prior evidence; [skip ci] requested. Claude/Antigravity discovery remains operator-assisted, all actual native controls unverified.

## Native Task Dispatcher (candidate; tests deferred)

Added task/role/dependency gating, native catalog/policy resolution, explicit context pack, model/effort preview, exact approved write-path proposal, content digests and structural result inspection. MCP now exposes twelve tools; existing count assertion updated, not executed. No client, native agent, test or actual game launched. No automatic task transition, permissions, acceptance or verified savings. [skip ci] requested.

## Automated validation resumed

The producer clarified that only real Codex client/pilot validation is deferred. Automated Python, MCP protocol, mocked native metadata and Godot regression checks continue normally. Added 20 offline test methods covering design views, model/effort selection, policy filtering, catalog freshness, mocked app-server pagination, task handoffs, result inspection and bound MCP policy. CI requested without a skip marker. Results pending; no real native agent or model invocation.

## Automated regression and Smart Context Router

[Run 46913143362](https://github.com/Pexex/game-studio-pro-max/actions/runs/46913143362) at 5dfeea8a487fa9bd887ff71789e7f86c2f188483: full Python regression passed (158 tests); Godot installation and headless/OpenGL validation step succeeded. Smart Context Router adds local lexical ranking and scope bounds, mandatory-note preservation, role-scoped skill proposals, opt-in dispatcher and included-source delta. New automated tests requested in CI; results pending. No real Codex invocation or token measurement.

## Token Governor validation

[CI 46914466735](https://github.com/Pexex/game-studio-pro-max/actions/runs/46914466735) at dcfb0d0: full Python and Godot headless/OpenGL steps succeeded. Added 12 offline Token Governor tests for reservation, settlement, unknown usage, overrun, review pool, cross-task budgets, retry escalation, stale packet, locking, legacy behavior and invalid data. New CI requested; results pending. No real native invocation or verified usage.

## Shared Memory validation

Token Governor commit 47f6624 has no visible CI run at last inspection; do not promote its 12 tests to passed. Shared Memory adds 11 offline regression tests for proposal/review, provenance gates, conflicts, supersession, required context, MCP isolation and locking. New CI requested by normal commit; results pending. Last confirmed successful full CI: 46914466735 (169 Python tests, 276 Godot checks, ten scenes).

Follow-up: preserve direct-script compatibility for task/pack CLIs and validate required memory IDs at task creation, approval and start. Added one more offline test (12 memory tests total). CI remains unconfirmed.

## Parallel scheduling validation

Thirteen new offline tests added. Full CI requested by normal commit. Token Governor and Shared Memory CI still unconfirmed; last successful run 46914466735. No native Codex test executed. Local container cannot resolve github.com for checkout; no local full-suite claim.

Follow-up binds parallel scope into actual dispatcher packets and adds one integration regression test (14 new tests for parallel orchestration in total). CI not yet confirmed.

## Adaptive Optimization validation

Confirmed Token Governor CI 46925283683: 181 Python tests and Godot steps passed. Shared Memory CI 46932485538: 193 Python tests and Godot steps passed. Parallel head 7824010 not yet confirmed. New optimization tests are offline fixtures only; native Codex pilot remains deferred.

Twelve optimization tests added, including historical packet binding, full task cost, missing/unknown usage, quality, minimum samples, stale ledger and untracked started task coverage. CI pending.

## Studio Director Runtime validation

CI 46946761120 on 0adaea4 passed 219 Python tests, 9 Godot suites / 276 checks / 10 scenes. This validates parallel orchestration and adaptive optimization. Runtime adds 14 offline regression methods; new head CI pending. No live Codex session or model calls.

Follow-up adds two regressions for locked snapshot confirmation and stale-reservation recovery visibility (16 new runtime tests total). CI pending for follow-up head.

CI 47087765216 on 85f81d6 passed 235 Python tests and all Godot steps (9 suites, 276 checks, 10 scenes). Native Host Bridge adds 12 offline tests using fictional native settings; new head CI pending. No actual native session or API calls.

Two follow-up bridge tests cover malformed original results and rehashed mismatched handoffs (14 new bridge tests total). CI pending.

Initial bridge CI 47088340326 ran 247 tests with one error: the test fixture shallow-copied a nested usage dictionary and mutated the hashed handoff template. The integrity check correctly rejected it. Deep-copy the template in the test; rerun the full suite, including Godot. No production integrity check relaxed.

Native bridge CI 47088503549 on fba4003 passed 249 Python tests and all Godot steps (9 suites, 276 checks, 10 scenes). Studio Setup adds 12 offline regression methods covering previews, private state, managed updates, unmanaged conflicts, retired/missing files, budget preservation, path boundaries and diagnostics. New CI pending.

Setup follow-up adds two tests for outstanding-reservation blocking and managed-history bounds (14 new setup tests total). Full CI pending.

Studio Setup final CI 47089221186 on e0b1efa passed 263 Python tests, 276 Godot checks and 10 scenes. Consolidation adds a fixed unified CLI, client-assisted INSTALL.md, optional exact setup preview confirmation, refreshed multilingual README and architecture. Seven new offline test methods cover command help/forwarding, unknown command rejection, CLI install/doctor and preview drift. New CI pending. No native client launched.
