# Persistent task lifecycle — local MVP

The director's proposed JSON plan can now be stored as an Obsidian-compatible Markdown record in a vault selected explicitly by the user. No credentials, API calls, server or extra Python packages are required.

## Usage

Create a **private** vault directory outside this public repository. Use an existing directory and substitute its path for `../private-vault`. From the repository root:

```bash
python tools/studio_director.py "Prototype a tennis serve" --domain 3d --acceptance "Repeatable collision" --material > plan.json
python tools/studio_tasks.py --vault ../private-vault --project demo create --plan plan.json
```

Copy the returned task ID into the commands below (replace TASK-ID). The plan file must be UTF-8 JSON; on Windows PowerShell 5.1 use a UTF-8 file rather than the default UTF-16 redirection. Do not put private plans in a public repository.

```bash
python tools/studio_tasks.py --vault ../private-vault --project demo show TASK-ID
python tools/studio_tasks.py --vault ../private-vault --project demo approve TASK-ID --actor executive-producer --note "Producer approved scope"
python tools/studio_tasks.py --vault ../private-vault --project demo start TASK-ID --actor gameplay-programmer --note "Implementation started"
python tools/studio_tasks.py --vault ../private-vault --project demo submit TASK-ID --actor gameplay-programmer --note "Actual test results and evidence paths"
python tools/studio_tasks.py --vault ../private-vault --project demo accept TASK-ID --actor qa-engineer --note "Independent review evidence"
python tools/studio_tasks.py --vault ../private-vault --project demo close TASK-ID --actor executive-producer --note "Final acceptance"
```

These are example commands, not assertions that work or approval occurred. Never invoke approve/close without the producer's actual permission or accept without independent evidence.

## Lifecycle

proposed → approved → in_progress → submitted → reviewed → done

A reviewer can reject a submission back to in_progress with evidence. A plan without a reviewer can be closed by the producer after submission. Every transition requires a note. The same actor cannot occupy owner and reviewer in a plan.

## Persistence and limits

Records reside at `03-Projects/<project>/Tasks/TASK-<uuid>.md` under the selected vault. YAML properties expose status, owner and reviewer; canonical JSON stores the plan and timestamped events. Open records in Obsidian, but modify them through the CLI. Writes are atomic, with an exclusive local lock; a crash can leave a lock that requires manual removal after confirming no writer is active. Do not treat Git/Obsidian Sync as a distributed lock. Resolve conflicting edits manually.

The CLI enforces a local transition protocol, **not authentication, tamper-proof history or authorization**. Actor IDs are asserted by the caller; only trusted local writers may access the vault. It does not independently verify the truth of evidence, that role IDs are in the registry, that plans originate from the director, or that QA actually ran. Do not treat a reviewer field as real independent review. Local priorities, dependency queues, listing and limited cancellation are described in [TASK_SCHEDULER.md](TASK_SCHEDULER.md). Native execution and cross-device concurrency remain future work.

## Testing

`python -m unittest discover -s tests -v`

Seven new tests cover lifecycle, rejection, wrong actors, skipping review, no-review tasks, invalid paths, empty notes, locks, inconsistent Markdown and cost/self-review constraints. Local module tests are not a full checkout or native client integration test.
