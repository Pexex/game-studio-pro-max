# Public Game Studio Benchmark v1

An engine-independent, synthetic, data-only screening suite. No private game, paid API, third-party assets, inference or execution of submitted code is required by the evaluator. The suite is not a representative measure of full game development, creative quality, architecture or arbitrary programming. It tests five bounded task types:

| Case | Domain | Delivery |
| --- | --- | --- |
| inventory-transaction | Programming logic | Declarative patch, simulated transactions |
| reward-regression | Bug diagnosis | Defect IDs, safe transaction ordering |
| economy-balance | Systems design | Three prices satisfying multiple constraints |
| save-contract-doc | Documentation | Structured API reference |
| quest-graph-review | Technical review | Missing edges, cycles, blocked quests |

All fixtures and rubric IDs are public. Evaluator source and reference solutions are public too; do not claim a blind or uncontaminated benchmark. Give each worker only its case export and authorized task tools, not the evaluator source, reference answers, prior solutions or other trial histories. Use a fresh isolated disposable directory per trial, outside the game and private vault. Native models may already know public material; record that limitation. A future rotating holdout suite is needed for stronger generalization.

## Offline use

```bash
python -m tools.studio benchmark list
python -m tools.studio benchmark case --id inventory-transaction
python -m tools.studio benchmark score --id inventory-transaction --answer /private/answer.json
python -m tools.studio benchmark spec --host codex --client-version OBSERVED_VERSION --model OBSERVED_MODEL --effort OBSERVED_EFFORT --controls /private/controls.json
```

Save the spec JSON privately and pass it to calibration plan. Use the returned fixture/rubric hashes and exact plan digest for subsequent calibration report. The spec compares single versus reviewed strategy at the same owner model/effort; it is a bundled workflow comparison, not an isolated estimate of skill, role or tool-filter effects. Other dimensions can be studied separately with calibration plan. The controls document must freeze framework revision, installed client and account conditions, case input, allowed tools, time/token budget and stop procedure, actual director/reviewer settings, evaluation protocol and trial isolation. Its digest binds the selected document but does not validate the truth of its claims.

The score command consumes only bounded JSON and evaluates deterministic criteria; no code runs. It returns answer/fixture/rubric digests and criterion booleans, not usage, acceptance authorization or a completed calibration observation. Preserve source answer and score privately. An invalid or missing answer is a failed or incomplete trial, not an excluded trial. Record every planned run, including failures and retries, with actual elapsed time, requests and complete phase usage including director/reviewer/evaluation overhead. Never fabricate missing telemetry. A human confirms the evidence and maps the score into the existing calibration observation schema. Neither scoring nor a plan authorizes execution.

## First practical pilot: two matched runs only

1. Pin an approved CI-tested main commit, follow managed update preview/approval and Doctor. Refresh the native catalog with genuine discovery without editing timestamps or approval policy.
2. Run the offline tests and score only synthetic examples in disposable folders. Create the full five-case plan, but propose execution of one matched pair first. Do not launch anything until separate producer approval of actual models, budget, scopes and stop procedure. If native cancellation or telemetry is not demonstrated, do not call the limit a hard cap; explicitly assess whether the producer accepts the exposure.
3. Baseline: fresh ordinary agent, identical public case and allowed evidence, no framework orchestration. Candidate: fresh Director/owner/reviewer workflow, compact brief, T0 administration, no irrelevant tools or inherited history. Hold owner model/effort fixed; evaluation is identical. No private game files, no global settings changes or paid inference.
4. Score the two answers outside worker sessions, record the complete usage scope and limitations, and report both arms even on failure. Stop after the first matched pair; it is exploratory and cannot satisfy the five-distinct-case promotion gate. Do not automatically run the other eight trials or alter policies.
5. Review actual costs, quality, missing measurements and native isolation before proposing further pairs. A framework that costs more or performs worse must be reported as such.

See [Model Calibration Lab](MODEL_CALIBRATION.md), [Native Execution Monitor](NATIVE_EXECUTION_MONITOR.md), [Tool Exposure](TOOL_EXPOSURE.md) and [private game pilot protocol](PILOT_PROTOCOL.md). This benchmark does not replace independent substantive review or manual playtesting in a real project.
