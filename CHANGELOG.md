# Changelog

## Unreleased — proposed v1.0.0-rc.1

No release or tag has been published by this entry. See [candidate gates](docs/RELEASE_CANDIDATE.md) for release policy and evidence requirements.

### Fixed

- Explicit opt-in to reuse an existing vault strictly inside a game, preserving notes and keeping the framework disjoint. Nested layout is reported by setup and doctor; Git/sync privacy remains unverified.

### Fixed

- Explicitly close SQLite context-index connections on successful and exceptional paths; keep transactional rollback and test file-handle release.
- Handle unavailable symlink privileges in two platform-dependent tests without weakening the production rejection checks; add Windows Python CI alongside existing Linux/Godot validation and include benchmark fixtures in CI path filters.

### Added

- Bounded foreground Codex stdio transport for already-owned streams, scoped interrupt preview, event polling and synthetic child-process validation; no native launch.

- Scoped Codex turn controller and offline replay with pre-execution baseline, silence guard, single interrupt request preparation and terminal/final evidence checks.

- Explicit reused-session closed-turn correction for settled unknown owner usage, schema-3 interval attribution, same-thread nonoverlap and exact approved atomic ledger update.

- Read-only Adaptive Delegation Governor proposes T0, direct, virtual specialist, delegated or studio execution based on task requirements, capability assertions and total estimated usage. No bypass of local budget or review admission.

- Public data-only benchmark suite with five synthetic challenges, deterministic scoring, matched calibration spec and a staged native pilot protocol.

- Offline matched Model Calibration Lab for model, effort and strategy comparisons, including failures, missing metrics and coordination overhead.

- Reservation-bound offline native execution monitor decision core with latched token/time/advance thresholds and conservative stop handling.

- Optional per-process MCP tool allowlist and exposure preview with canonical schema-byte counts; no host configuration changes.

- Opt-in Context Governor limits for selected context, complete worker brief, source count and result bytes, with exact brief digest and preserved required evidence.

- Seven bounded read-only T0 controller operations for task/wave/budget/brief/result/telemetry summaries and explicit file integrity checks.

- Optional governed budget policy adoption and digest-approved policy changes with atomic active values/history, explicit review-reserve disclosure and legacy compatibility.

- Historical unknown-usage reconciliation from selected Codex telemetry evidence, with producer-approved preview, atomic version 2 ledger amendments and preserved original reservations/outcomes.

- Compact specialist brief export (PR 8) and offline Codex v2 telemetry inspection from selected private exports; no ledger mutation or live monitoring.

- Trilingual copy-ready prompt library for supervised installation, existing vault reuse, operational configuration, assessment, pilot, session resume, update and reporting.

- Portable specialist contracts, domain routing, reusable game design skills, genre/style catalog, mechanics composition, anti-pattern reviews and local simulations.
- Obsidian-compatible task lifecycle, checkpoints, context packs, bounded retrieval, approved memory and source provenance.
- Godot reference library and integration planner, with ten example scenes and offline validation.
- Local read-only MCP hub (19 tools) and unified CLI (34 commands).
- Adaptive model/effort advisory router, host-specific catalog and policy, structured task handoff, token governor, parallel wave planning and reviewed optimization observations.
- Supervised Studio Director runtime and manual native session handoff/receipt bridge for Codex, Claude Code and Antigravity.
- Project-local installation, update and doctor with managed hashes and optional exact preview digest confirmation; client-assisted installation guide and three-language READMEs.

### Validation and limitations

- Setup CI run [47089221186](https://github.com/Pexex/game-studio-pro-max/actions/runs/47089221186): 263 Python tests, 276 Godot checks and ten scenes passed.
- Consolidation CI run [47090015582](https://github.com/Pexex/game-studio-pro-max/actions/runs/47090015582) succeeded at commit `4ddc017cc40327857df988d06b463bba53b42c54`; evidence does not automatically transfer to a later commit.
- Live native execution and real game pilots are deferred. No verified actual token savings, automatic native process orchestration, hard host budget enforcement, global install, automatic rollback or paid inference API. Godot candidates require manual playability and integration review.
- License/provenance and final archive review remain release gates. See [upstream provenance](docs/UPSTREAM_SKILLS.md), [license](LICENSE) and [installation](INSTALL.md).
