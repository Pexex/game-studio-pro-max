# Roadmap
## Milestone 0 — Foundation
- [x] Repository initialized
- [x] Free-only governance and upstream provenance
- [x] Agent registry and portable role contracts
- [x] Obsidian vault and context templates
- [ ] Smoke test repository checkout and execute local search in a Codex environment
## Milestone 1 — Working MVP
- [x] Deterministic director routing (45 domains; all non-coordinator roles routable)
- [x] Local Markdown task lifecycle and seven unit tests
- [x] Local task queue, priorities, dependency gates and limited cancellation (implementation)
- [x] Scheduler regression tests: 8/8 passed on verified local copies
- [x] Local session checkpoints, freshness checks and 7/7 checkpoint tests
- [ ] Lock recovery and full repository integration tests
- [ ] End-to-end test in a repository checkout
- [x] Project-scoped Codex and Claude Code definition generator and selective installer
- [x] Seven installer fixture tests; published blobs match tested files
- [ ] Native client execution, actual permission and orchestration validation
- [x] Native-host-only architecture; remove experimental direct inference adapter
- [x] Verify Antigravity native agent and skill formats against official documentation
- [x] Antigravity project definition generator and installer fixture tests
- [ ] Native Antigravity execution and permission smoke test
- [ ] Full local retrieval/index CLI and structured handoff validator
- [x] Budgeted context packs, lightweight skill catalog, SHA-256 manifests and delta reporting
- [x] Synthetic character-volume benchmark and eight new unit tests
- [ ] Real-project token benchmarks and automatic retrieval relevance evaluation
- [ ] Optional private game pilots (deferred; framework development remains independent)
- [x] Twelve original advanced design skills; fourteen specialized role contracts
- [x] Remaining 27 role contracts specialized; all 41 roles have domain-specific guidance
- [x] 45 explicit routes covering 40 task owners; five director fixture tests passed
- [x] Eight genre templates and 24 reusable mechanic patterns with explicit routes, tests and suggested teams
- [x] Mechanics Composer: explicit selection, reference dependency closure, review prompts and GDD outline; eight fixture tests
- [x] Expanded library: 73 mechanics, 32 genre templates, 16 experience styles; catalog-defined composition rules
- [x] 13 Composer tests passed (eight regression and five catalog-rule tests)
- [x] Game Design Atlas: metadata search, genre/category filters and pagination
- [x] Hybrid Composer: multi-genre union, selection provenance, style principles and five style review prompts
- [x] 23 Atlas/Composer/Hybrid fixture tests (13 regression, 10 new)
- [x] Implement library queries through local MCP: atlas, composition, Godot integration and bounded reference reads
- [ ] Validate new MCP tools and live host discovery (deferred)
- [x] Sixteen original design anti-pattern review cards and metadata index
- [x] Simulation Lab MVP: combat, stamina and resource-ledger models; eight unit tests
- [x] Seeded weighted loot/hard pity, cumulative progression, cooldown models and one-variable sensitivity sweeps
- [x] 18 Simulation Lab tests passed (8 regression, 10 new); CLI loot example reproduced
- [x] Seeded stationary-target combat, build comparison and analytical projectile/net clearance model
- [x] 29 simulation tests passed (18 regression, 11 new); two example CLIs executed
- [ ] Equal-time combat comparisons, dynamic encounters, drag/spin and three-dimensional sports physics, multi-variable experiments
- [x] First Godot implementation candidate pack: five components, integrated training demo and headless test script
- [x] Platformer and Inventory candidates: four components, two scenes, 25 additional written checks
- [x] Run all Godot reference headless checks and OpenGL scene smoke
- [ ] Manually validate inputs and rendering in the editor
- [ ] Full end-to-end design pilot and playtest evidence
## Milestone 2 — Integrations
- [x] Local read-only Studio MCP Hub: six baseline tools, project scope and bounded responses
- [x] Extend Hub to ten tools; design-library views and reference-by-ID (candidate)
- [x] Eight MCP tests including subprocess stdio exchange; 42 regression tests passed
- [ ] Live MCP discovery and invocation in Codex, Claude Code and Antigravity
- [x] Advisory tool registry: eleven candidates, capability and role selection, local diagnostics
- [x] Seven registry tests; 49 local regression tests passed
- [ ] Audit and validate specific external tool/MCP adapters
- [ ] Validate native Claude/Codex/Antigravity subagent support
- [ ] CI and release after cost/safety review

- [x] Narrative candidates: dialogue, relationships, quest lifecycle and example scene
- [ ] Narrative save/load, localization and integrated quest rewards

- [x] RPG candidates: equipment modifiers, timed effects and cumulative XP
- [ ] Integrate inventory ownership, combat and RPG persistence

- [x] Card Game candidates: deck construction, zones, energy costs and bounded FIFO effects
- [ ] Card Game priority/interrupts, reactive triggers, targeting, persistence and real engine validation

- [x] Add optional Godot CI and locally runnable headless validation harness
- [x] Obtain and record real engine CI runs; correct failures before extending candidate packs
- [ ] Validate a supported Godot release and manually review input/rendering

- [x] First Godot 4.3 CI run: 137 checks and six scene smokes passed (run 46860394814)
- [x] Farming candidates: calendar, weather, crop growth and inventory integration
- [x] Validate Farming extension in CI
- [ ] Review manual playability and supported engine release

- [x] Farming CI: 166/166 checks and seven scenes passed (run 46862080521)
- [x] Sports candidates: analytic 3D ballistics, court impact, charged-shot training scene
- [ ] Sports CI, player movement, rally, real-world calibration and manual playtest

- [x] Diagnose Sports CI: 194 checks passed; dummy renderer failed scene smoke
- [x] Add actual OpenGL smoke mode and correct primitive material assignment
- [x] Confirm corrected CI before promoting Sports candidates

- [x] Corrected Sports CI passed all 194 checks and eight OpenGL scenes
- [x] Strategy candidates: cardinal grid, binary line of sight, fixed turn cycle and AP reuse
- [x] Strategy CI
- [ ] Initiative, partial cover and playtest

- [x] Strategy CI: 231 checks and nine OpenGL scenes passed
- [x] Persistence candidate: bounded versioned JSON, digest, backup recovery, migrations and narrative adapter
- [x] Persistence CI
- [ ] Crash/fault-injection testing and pilot projects

- [x] Persistence CI: 276 checks, ten OpenGL scenes passed
- [x] Integration planner, evidence manifest and pilot proposals
- [x] Confirm planner CI: 13 tests passed
- [x] Define private pilot protocol and measurement template
- [ ] Full Python regression at final PR head; human merge approval
- [ ] Optional private pilot source inspection and scoped integration (deferred)

- [x] Adaptive Intelligence Router candidate: five profiles, all 41 role defaults, deterministic CLI and MCP recommendation
- [ ] Native model capability mapping, structured delegation and actual token measurement (validation deferred)

- [x] Native model/effort pair selection from explicit current-host inventory (candidate)
- [ ] Discover and apply actual host-supported model/effort controls; calibrate relative ranks (deferred)

- [x] Candidate Codex app-server model/list discovery; normalized operator picker import for other native clients
- [x] Expiring native catalog, authorized policy intersection and reusable MCP-bound files
- [ ] Validate live discovery, account identity and native application per task (deferred)
- [ ] Structured delegation contracts and token governor

- [x] Native Task Dispatcher candidate: active task gates, role-specific context, native pair preview and structured result inspection
- [ ] Validate effective native invocation; add usage ledger and budget governor (deferred)

- [x] Restore automated regression and add offline native routing/dispatcher/design tool coverage
- [ ] Record automated CI result at current head
- [ ] Real Codex pilot, native model/effort application and actual token measurement remain deferred

- [x] Smart Context Router: local role-scoped skill suggestions, declared project note roots, mandatory-note preservation, opt-in dispatcher ranking and included-source delta
- [ ] Token Governor and usage ledger; actual native pilot and measured token savings remain pending

- [x] Token Governor: opt-in project/task/role allowances, review reserve, atomic local reservation/settlement, unknown usage holds, retry gates and read-only MCP report
- [ ] Shared memory reconciliation and evidence-aware parallel scheduling; native pilot and actual usage measurements pending

- [x] Shared Memory Engine: reviewed project-local claims, explicit topic replacement, provenance, conflict audit, mandatory context IDs and read-only MCP retrieval
- [ ] Evidence-aware parallel scheduling and measured optimization; live Codex pilot remains deferred

- [x] Parallel Orchestration Engine: conservative wave preview, declared read/write scopes, dependency/priority gates, aggregate budget simulation and atomic batch reservation on the existing ledger
- [ ] Native parallel invocation, actual diff isolation, measured throughput and evidence-driven optimization; Codex pilot deferred

- [x] Adaptive Optimization Engine: producer-reviewed task-level observations, cohort comparison, retry-inclusive accounting and controlled-pilot suggestions
- [ ] Controlled experiments for skills/context/parallel throughput, policy calibration and live native validation

- [x] Studio Director Runtime: supervised wave planning, exact-bundle confirmation, atomic reservation, result inspection and explicit settlement
- [ ] Native launch adapters, live host confirmation, controlled pilot and recovery validation (deferred)

- [x] Native Host Bridge: portable manual handoffs, session attestations and normalized result receipts for three hosts
- [x] Installation/update diagnostics and streamlined setup (managed hashes, private state, optional explicit budget, no native launch)
- [x] Consolidate entry points and architecture documentation; client-assisted setup with exact preview confirmation
- [x] Prepare release candidate policy and unreleased changelog ([release gates](RELEASE_CANDIDATE.md), [changelog](../CHANGELOG.md))
- [ ] Execute offline release gates at the final candidate commit, review source archive and obtain explicit publication approval
- [ ] Live native client pilot (deferred; required before claiming verified native execution)

- [x] Compact specialist brief: controller keeps operational envelope; worker receives selected context and result schema (PR 8 merged).
- [x] Native telemetry offline candidate: explicit Codex v2 export, cumulative/last comparison, scope and stop assertions, conservative coverage report.
- [ ] Validate against version-matched private native exports; live monitoring and interruption are separate work.
- [ ] Historical budget reconciliation and policy-change governance; do not reset ledger.

- [x] Historical budget reconciliation candidate: digest-bound preview, locked atomic amendment, duplicate-thread rejection and versioned history.
- [ ] Private real-export verification and policy-change governance.

- [x] Optional budget policy governance candidate: explicit adoption, exact preview, separate approval, atomic active policy and history.
- [ ] Validate migration and actual private approvals in native pilot; evaluate mandatory enforcement and native model policy governance.

- [x] T0 controller candidate: seven fixed read-only operations, compact outputs and explicit file verification.
- [ ] Context Governor: measure and constrain framework-side context/outputs; native overhead remains separate.

- [x] Context Governor candidate: per-dispatch pack/brief/source/result limits, exact worker brief measurements, pre-reservation and handoff checks.
- [ ] Native tool exposure, request monitoring and measured comparison remain pending.

- [x] Tool Exposure Optimizer candidate: explicit MCP process allowlist, compact schema-size preview, list/call enforcement.
- [ ] Validate installed host's per-worker isolation and tool visibility; native overhead and savings remain unverified.

- [x] Native Execution Monitor decision core: reservation-bound plan, cumulative snapshot and clock evaluation, latched stop reasons, offline tests.
- [ ] Live native transport, fresh-event watchdog, authenticated binding and verified interruption remain unimplemented.

- [x] Model Calibration Lab candidate: predeclared matched model/effort/strategy observations, full planned-trial coverage, explicit quality and overhead gates.
- [ ] Public synthetic benchmark fixture and controlled native experiments with producer approval; no measured savings yet.

- [x] Public Game Studio Benchmark v1: five engine-independent data-only fixtures, deterministic rubric scoring and calibration specification.
- [ ] Controlled native matched pair, complete telemetry and review; live interruption and broader holdout cases remain pending.

- [x] Adaptive Delegation Governor candidate: task-bound hybrid mode advice, conservative budget checks, mandatory independent review and explicit uncertainty.
- [ ] Current-session accounting, live native monitoring/interruption and revised hybrid benchmark remain pending.

- [x] Incremental Session Accounting candidate: closed-turn interval correction, existing unknown owner attempts, nonoverlap and turn uniqueness in schema-3 ledger.
- [ ] Pre-execution baseline binding, live collection, current-session runtime settlement and verified interruption remain unimplemented.

- [x] Native Execution Controller candidate: reservation-bound baseline, scoped single-turn events, silence threshold, single interrupt request preparation and final evidence.
- [ ] Owning native transport, actual connection/start binding, live clock, verified stop and runtime settlement integration remain pending.

- [x] Codex transport candidate: bounded stdio framing, foreground event pump, explicit scoped interrupt, synthetic process tests.
- [ ] Actual native initialization/start-response ownership, complete notification routing, final quiescence and live verification remain pending.
