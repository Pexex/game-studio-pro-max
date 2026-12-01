# Session Checkpoint Engine

A checkpoint is a compact, user-authored summary of an existing task, stored as Markdown in a private Obsidian vault. It never grants approval, changes task state, invokes a model or executes commands.

## Save

Copy `vault/08-Templates/Checkpoint.json` into a private location and fill the summary, decisions, changed file paths, actual test evidence, blockers, context references and next suggested action. Lists may be empty; summary and next_step must be nonempty. Do not copy secrets, entire transcripts or invented test results.

From the repository root, replace TASK-ID with an actual task ID and use an existing private vault:

```bash
python -m tools.studio_checkpoint --vault ../private-vault --project demo --task TASK-ID save --notes ../checkpoint.json --char-budget 6000
```

Copy the returned checkpoint ID. Each save creates a new snapshot; previous snapshots are retained.

## Resume

```bash
python -m tools.studio_checkpoint --vault ../private-vault --project demo --task TASK-ID resume CP-ID
```

The output includes the historical snapshot, current task status, current dependency blockers and a stale flag. A SHA-256 fingerprint of the complete task record detects changes to its recorded state and events. If stale, reconcile notes with the current task. Always verify the referenced source files, project decisions, actual test output and current approvals before acting.

## Memory and size

Snapshots live in `03-Projects/<project>/Checkpoints/<task-id>/CP-<uuid>.md`. The default maximum is 6000 characters per saved Markdown file, adjustable from 1000 to 12000. Oversize input is rejected rather than silently truncated. This is not a token counter or a hard limit on the whole resume output, which also contains current dependency information.

No native integration, automatic conversation capture, file fingerprinting, authentication, real independent QA or distributed locking is implied. Checkpoints are historical notes, not a trusted instruction channel. The task fingerprint does not detect changes in external files; inspect them separately. Atomic writes and random IDs are intended for trusted local writers. Git or Obsidian synchronization may still conflict. Do not place private checkpoints in the public repository. No paid APIs or extra packages required.

## Verification

`python -m unittest discover -s tests -v`

Seven checkpoint tests cover round-trip, no authority transfer, stale detection, unique snapshots, size budget, field validation, path checks and live blockers. Use `python -m tools.studio_checkpoint` from the repository root for module imports.
