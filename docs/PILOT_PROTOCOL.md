# Private game pilot protocol — proposed, not authorized

## Purpose
Measure whether Game Studio Pro Max improves a real game development task without reducing quality. A successful reference lab is a prerequisite, not evidence of actual integration or token savings.

## Entry gate
- Human approves framework PR and selects the exact private game checkout, commit, engine version, host and scope. Do not publish game source, story, assets, credentials or private vault content to the public framework repository.
- Inspect project architecture read-only: project settings, input map, autoloads, scenes, save schema, existing tests, current behavior and license constraints. Record file paths and baseline commit privately.
- Run the existing project baseline on its own engine version. If it fails, stop and document the baseline failure. Godot 4.3 lab evidence is not evidence for another version.
- Use a separate disposable worktree or copy per trial. No overwrite of existing project files, global host settings or production saves. Install native adapter only after preview and approval; do not grant additional write/command permissions automatically.

## Pilot 1 — narrative slice
Proposed scope: one existing authored dialogue choice changes a relationship or quest state; save and reload; continue without duplicating the consequence. Use existing project content and systems where possible. If the game already supports this, choose one bounded regression fix or missing integration instead of replacing working architecture. Confirm actual project requirements before choosing the task.

Reference proposal:
```bash
python -m tools.studio_integrate --genre narrative-adventure --mechanic inventory --style story-driven --format markdown
```
Review event ordering, repeated choices, save schema, version migration, failure recovery and player feedback. The reference checkpoint store is not automatically the target save format. Acceptance: normal path, invalid/repeated action, save/reload continuity, failure behavior, no unrelated regressions, manual UI check. Test with disposable saves.

## Pilot 2 — sports slice
Proposed scope: one controllable serve with repeatable launch, net/line result and scoring. Use the actual game engine and inputs. Reference 3D ballistics is analytical, movement is 2D and collision classification is not a full physics solver. Calibrate feel and physics separately; manual playtest is mandatory.

## Fair comparison
Run the same approved task twice from identical clean baseline commits in separate worktrees, with the same host/model/version, reasoning setting, available tools, acceptance criteria and time budget. Control: ordinary agent workflow with the same project instructions but no framework-specific routing, context packs or checkpoints. Treatment: Studio Director routes the task, loads minimum required skills/context, records plan, uses native roles or explicit manual handoffs, and saves a checkpoint. Do not share solutions, conversation history or generated files between trials. Alternate order across later tasks; a single paired trial is exploratory, not causal proof. Record all deviations, failed attempts and human intervention. Independent reviewer should assess both patches against the same acceptance criteria, preferably without knowing trial label.

## Measurement
Record host-reported input/output tokens, cached input and reasoning tokens if available, using the same definitions in both arms. Include all agent turns and retries. If unavailable, leave null and report character volume separately; never estimate real tokens from characters. Record wall-clock elapsed time, active human minutes, task attempts, acceptance results, regressions, files changed, actual costs if exposed, and whether native roles really ran. No paid API required. Existing subscriptions may have usage limits; free tooling is not a promise of unlimited inference.

Token reduction = 100 * (control total - treatment total) / control total, only when comparable positive control token count and complete treatment count are available. Report raw values and cached/reasoning definitions. Negative reduction is an increase. Do not claim success if treatment misses acceptance, has unreviewed regressions or needs substantially more human repair.

## Resume test
At the same agreed task milestone, stop both sessions. Record current commit, unresolved blockers and next step privately. For treatment, use the existing task lifecycle and session checkpoint CLI; control uses its ordinary notes. Start fresh sessions, without old chat transcripts, with equivalent access to current source. Verify the resumed agent identifies the correct task, decisions, current file state, blockers and next action without inventing approval or test results. Record time, context volume and missed facts. Checkpoint is historical; revalidate external files and approvals.

## Exit gate
Record evidence paths, actual command results, independent review and manual playtest in the private evaluation template. Mark each trial accepted, rejected or incomplete; report blockers and confounders. No automatic merge, no automatic task approval, no real-game source copied into the public framework. Use findings to prioritize fixes, not expand the library by default.

Template: [Pilot evaluation](../vault/08-Templates/Pilot-Evaluation.md). See [Task lifecycle](TASK_LIFECYCLE.md), [Session checkpoints](SESSION_CHECKPOINT.md), [Native adapters](NATIVE_ADAPTERS.md) and [Integration Kit](INTEGRATION_KIT.md).
