# Adaptive Optimization Engine

An opt-in local observational evaluation loop. No inference, native host launch, paid service or automatic modification of routing policy. Declare evaluation_group (stable slug) in a task plan before approval, grouping comparable tasks with the same acceptance rubric. Only compare within the same native host, owner/reviewer, operation, complexity, risk, profile, review pair, skill fingerprints and acceptance text digest. The owner model/effort pair is the comparison variant. Matching labels do not establish equivalent difficulty.

## Record a reviewed outcome

Keep every original dispatch packet and structured result privately, including failed/abandoned attempts. Reserve and settle all attempts using the Token Governor. Finish independent review and close the task. The producer checks actual diffs, tests and evidence; rate quality on a fixed rubric: 1 unusable, 2 major deficiencies, 3 meets only minimum, 4 meets acceptance with evidence, 5 exceeds acceptance without scope creep. Use the same rubric across the group. Save a JSON array of objects with exactly packet and result fields (result null if unavailable). Use actual host-reported total tokens or null, never estimates. The record command requires all ledger attempts and validates historical task revisions, packet hashes, result settings, ledger totals and final delivery cycle. Earlier packets without routing dimensions are excluded, not guessed.

```bash
python -m tools.studio_optimization --vault /private/vault --project demo record --task TASK-... --bundle /private/attempts.json --actor executive-producer --quality 4 --note "Reviewed diff and acceptance" --evidence "test-run:123"
python -m tools.studio_optimization --vault /private/vault --project demo report --group inventory-fixtures
```

Registry: .studio-optimization/observations.json, ignored by Git. One evaluation per closed task; no automatic correction/rollover. Bounded to 250 records / 1 MiB; uses existing budget lock and atomic replacement. Only compact metrics, evidence references and digests are retained, not packet bodies. Actor assertions are not authentication. No independent telemetry or evidence verification.

## Compare

MCP studio_optimization is read-only. Report total owner + reviewer token usage, including failed attempts, median context characters, quality and retry rate. Unknown usage remains held in budget accounting, never treated as zero in comparisons. Exclude mixed configurations, unknown/mismatched settings, missing results, incomplete review cycle and quality below 4. Report excluded, stale and unrecorded ledger tasks. No recommendation while any tracked task in the group is missing, stale or excluded. At least five comparable tasks per variant, >=20% lower median reported tokens, no worse median quality or retry rate: propose a controlled pilot only. These are conservative initial heuristics, not statistical significance. No automatic policy update. Untracked work and confounding may remain. A controlled paired pilot must establish any real improvement before operator changes to native model policy. Context size is characters, not tokens.

Future controlled experiments: skill ablation with required evidence preserved, context selection, specialist assignment, concurrency and wall-clock throughput, budget tuning. Do not infer causal skill effectiveness, agent quality or parallel speed from these observations. No real Codex pilot performed.

Review profile and review routing dimensions are also held constant. Coverage includes started/closed group tasks without ledger attempts; future proposed/approved tasks without attempts do not block comparison. Changed ledger totals or outcome counts invalidate an observation. Report output is bounded to five cohorts, ten variants per cohort and five candidate suggestions, with full counts. This is a conservative screening tool, not a statistical estimator or policy optimizer.
