# Release candidate and distribution policy

Status: preparation for a proposed v1.0.0-rc.1 (not published). This document is a release gate, not evidence that every check has passed. Do not create a tag, merge or publish a release merely because this file exists.

## Scope

The first candidate is a local-first, supervised studio framework, not an autonomous multi-agent service. It includes 41 role contracts, 40 skills, 45 routing domains, 73 mechanics, 32 genres, 16 styles, 19 local read-only MCP tools, the unified 34-command Python CLI, and Godot reference components. The human approves revisions, file scopes, setup previews and work reservations. Native clients execute work separately. Do not describe advisory model/effort requests, token estimates, reservations or operator attestations as enforced settings, actual usage or verified execution.

## Distribution

- Canonical source: https://github.com/Pexex/game-studio-pro-max. Prefer the reviewed Git checkout pinned to an exact commit. After an approved release, provide the corresponding tag, full commit SHA, and GitHub source archive links. No executable installer or marketplace plugin is required.
- A source archive is a manual fallback: verify its provenance and SHA-256 if a digest is published, extract outside the game and vault, and review the installer. Unlike a Git checkout, an archive does not provide local Git revision history; do not claim git rev-parse verifies it. A digest alone is not a signature.
- Use INSTALL.md for client-assisted installation and docs/STUDIO_SETUP.md for manual operation. Python 3.10+ with SQLite FTS5; Git recommended for the canonical flow. No pip, API key, paid dependency or global permission changes. Obsidian optional. Native client subscription/limits are separate.
- Distribute only tracked, reviewed public source and documented assets. Never include a private vault, project source, native catalog/policy, ledger, local credentials, machine paths, live session receipts or unreviewed external assets. Inspect the actual archive contents before publication.
- Keep PT-BR, EN and ES READMEs aligned. Include the changelog, known limitations, license, attribution and exact validation evidence in release notes. No automatic upgrade: pin a reviewed revision and use the update preview, approval and doctor flow.

## Gate A — offline candidate readiness

Record exact candidate commit, CI run URL, environment, results and reviewer. Every item below is pending for a new candidate until evidence is recorded.

- [ ] Full Python unittest regression (including setup, CLI, context, budget, native handoff and runtime).
- [ ] Godot 4.3 compatibility baseline: import, headless suites, all 276 reference checks and ten OpenGL scene smokes; if suite counts change, explain the delta.
- [ ] Clean source checkout smoke: run unified CLI help and install preview/apply with an approved digest in disposable separate game/vault directories; doctor; repeat preview; update; verify conflict and stale-digest refusal. Repeat for codex, claude and antigravity definitions without launching any native client. Include explicit nested-vault opt-in, existing note preservation and reserved-path rejection.
- [ ] Check supported Python baseline, Windows path/quoting and at least one POSIX environment. The public CI includes a Windows Python regression job; require actual successful jobs on both Windows and Linux for the exact candidate. Report capability-dependent skips explicitly and do not treat skipped symlink tests as evidence of Windows symlink behavior. Distinguish actual runs from untested platform claims.
- [ ] Check README links, installation commands, public entry points, role/skill/catalog counts, known limitations and provenance/license coverage.
- [ ] Review distribution contents and verify no project-private or sensitive material. Review free-tool policy, subprocess and write boundaries. No new network/inference dependencies.
- [ ] Record unresolved findings, exact candidate SHA and reviewer approval. No release if critical failures, unsafe defaults, unreviewed provenance or failed regression remain.

## Gate B — native validation (deferred by producer)

These checks are not required to continue offline development. They are required before claiming the corresponding host works end-to-end; a stable 1.0 claiming native integration requires them.

- [ ] Codex: actual client-assisted setup, discovery, model/effort application, permissions, role dispatch, session receipts and recovery.
- [ ] Claude Code: equivalent real-client setup and native behavior verification.
- [ ] Antigravity: equivalent real-client setup and native behavior verification.
- [ ] Private pilot: independent review of game changes, context relevance and playability; measure actual token usage only when available and comparable. Do not publish private inputs.

An offline-only prerelease may be proposed after Gate A, even if Gate B remains deferred, provided the producer approves and the release title/notes explicitly state native execution is unverified. Do not call it a stable, production-ready autonomous studio.

## Upgrade and recovery

Back up/commit game changes and private state before upgrades. Resolve outstanding reservations before applying. Do not overwrite modified/unmanaged files or delete retired files. A failed or interrupted install may leave partial files; inspect the manifest and preview, reconcile manually, and rerun doctor. There is no transaction, automatic rollback or uninstall. Pinning an older checkout does not automatically roll back installed files or private state.

## Evidence at the start of preparation

- Setup final CI: https://github.com/Pexex/game-studio-pro-max/actions/runs/47089221186 (263 Python tests, 276 Godot checks, ten scenes).
- Consolidation CI: https://github.com/Pexex/game-studio-pro-max/actions/runs/47090015582 (commit 4ddc017cc40327857df988d06b463bba53b42c54; Python regression and Godot validation steps succeeded). Exact test counts for this run should be obtained from logs, not inferred from the previous run.
- These runs are historical evidence only for their own commits. No actual native client pilot, real token savings, complete license audit or release archive review is asserted here.

## Release note record

For each proposed release record: version, full commit SHA, scope, installation path, CI links and actual results, platform/host validation matrix, known blockers, provenance review, archive digest (if applicable), producer approval and publication link. Never include secret or private paths. Keep the record in the repository or public release notes.
