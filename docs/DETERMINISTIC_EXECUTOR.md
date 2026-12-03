# Deterministic Task Executor — T0 controller

Use known local procedures instead of asking a specialist to repeat administrative reasoning. This is a bounded read-only CLI, not a general script runner, agent launcher, task-state editor or permission sandbox. Python standard library only. No inference or network calls. The controller selects inputs explicitly; never give raw private exports or full operational envelopes to specialists.

## Operations

| Command | Returns |
| --- | --- |
| budget-summary | Active policy, governance status, aggregate accounting |
| task-summary | Task ID, owner, reviewer, status, blockers, digest |
| wave-summary | Validated bundle/packet digest and compact wave projection |
| brief-summary | Revalidated reserved worker brief length, UTF-8 size, digest; no brief text |
| result-summary | Existing structural result inspection (not proof of quality) |
| telemetry-summary | Selected Codex export usage and coverage, no raw events |
| verify-files | SHA-256 comparison of explicitly listed regular files |

```bash
python -m tools.studio t0 --help
python -m tools.studio t0 budget-summary --vault /private/vault --project demo
python -m tools.studio t0 wave-summary --vault /private/vault --project demo --input /private/wave.json
python -m tools.studio t0 verify-files --root /approved/game --input /private/file-manifest.json
```

The last command expects a JSON list of objects with exactly path (literal root-relative POSIX path) and sha256 (expected lowercase 64-hex digest). Use a separately approved baseline. Maximum 64 files, 1 MiB per file. No recursive scan, symlinks, reparse points, dot-prefixed components or arbitrary shell commands. Path checks are point-in-time and not protection against a concurrent privileged writer. A mismatch is reported as data, not an execution failure.

Use command-specific --help for other arguments. Structured inputs are bounded where newly loaded by this module; delegated existing readers retain their own limits. Compact JSON output is limited to 32 KiB; oversized results are refused, never silently truncated. The controller should retain full evidence privately and pass only required findings onward. These operations do not change task status or settle attempts; existing explicit approval workflows remain authoritative. No measured native token savings or host permission guarantees.

## Controller prompt

"Before requesting native inference, classify the work. Use T0 for supported deterministic controller operations, with approved inputs and exact scopes. Keep administrative work, hashes, budgets and usage inspection in the controller. Give specialists only the compact brief and necessary evidence. Do not infer task acceptance from structural validation. If a requested procedure is unsupported or evidence is missing, report the blocker and obtain approval rather than run arbitrary generated commands."
