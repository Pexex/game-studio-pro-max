# Token Governor — local accounting and admission

Opt-in, project-local, standard-library-only accounting. No inference, paid API, provider quota query, native generation cap or permission change. The operator chooses budgets; no universal defaults. All numbers below are illustrative, not recommendations or measured usage.

## Configure before dispatch

Create a private .studio-budget directory inside the project's 03-Projects/<project> directory and save policy.json:

```json
{
  "schema_version": 1,
  "project_tokens": 30000,
  "task_tokens": 12000,
  "role_tokens": 20000,
  "owner_attempt_tokens": 4000,
  "review_attempt_tokens": 3000,
  "project_review_reserve": 6000,
  "task_review_reserve": 3000,
  "max_attempts_per_phase": 3
}
```

Project allowance is cumulative for this ledger; task allowance covers both owner and reviewer; role allowance is per role across tasks. Owner admission preserves a project-wide review pool and, for tasks with a reviewer, a task review reserve. Reviews may use that pool. These are floors for owner admission, not a guarantee that every future review fits (role limits, overruns and other reviews still matter). No automatic time reset. Adjust policy explicitly when necessary; existing usage remains. Do not commit private ledgers or delete them to reset consumption. A missing policy in an existing budget directory fails closed. Existing projects without the directory retain unconfigured legacy behavior.

## Preview, reserve, settle

Dispatcher automatically reads configured policy and checks cumulative reported usage plus held reservations, pending attempts and phase attempt limit. Prior failed/abandoned attempts feed the existing intelligence router; two failures stop escalation even if the policy allows three attempts. No silent model downgrade or dropping required context. A preview is read-only, not a reservation.

After reviewing the dispatch packet, explicitly reserve through the local CLI before invoking the native agent:

```bash
python -m tools.studio_budget --vault /private/vault --project demo reserve --packet /private/packet.json
python -m tools.studio_budget --vault /private/vault --project demo settle --dispatch-id DSP-... --outcome completed --total-tokens 1200
python -m tools.studio_budget --vault /private/vault --project demo report
```

Use the actual dispatch ID and total reported by the native client for that attempt (not cumulative session usage). Omit --total-tokens when unavailable. Outcomes completed, failed, abandoned are operator reports, not task acceptance. Inspect the agent result separately using studio_dispatch inspect. Settlement is possible after task state changes so accounting does not lose usage. A missing total retains the full reservation, including abandoned attempts; this is a conservative allowance, not actual usage. Actual overruns are recorded in full and can block future admissions. No automatic unknown-usage correction in this version.

Reservation rechecks task revision, phase, dependencies, packet integrity, policy digest, attempt number and current capacity under an exclusive local lock. Duplicate dispatch IDs are refused. One unsettled attempt per task. A crashed process may leave ledger.lock; inspect and reconcile before manually removing a stale lock. Atomic replacement avoids partial writes, but no distributed lock, signature, tamper-proof audit or hard host enforcement. A trusted operator can bypass local controls; the native client must honor the workflow. Ledger limited to 1000 attempts / 1 MiB; no rollover implemented.

MCP studio_budget reports aggregates only. No write tools. Native handoff still requires actual approval, model/effort verification and host permissions. Never claim a reservation is a measured token count or that reported totals capture all parent/session/tool overhead. Actual Codex pilot remains deferred.

## Concurrent admission

Single and batch reservations share the same ledger lock, enforce a maximum of four active recorded attempts, and refuse conflicting or undeclared concurrent scopes. Review remains exclusive. Batch admission is all-or-none; settle only after confirming native execution has stopped. See [Parallel Orchestration](PARALLEL_ORCHESTRATION.md).
