# Model Calibration Lab — matched offline evaluation

The existing Adaptive Optimization Engine records reviewed production observations. This separate lab evaluates predeclared matched experiments, including failed, abandoned and missing trials. It does not launch models, alter native settings, change policies, write ledgers, rank all models or infer subscription costs.

## Plan

Use an explicitly selected private JSON specification and run:

```bash
python -m tools.studio calibration plan --spec /private/calibration.json
python -m tools.studio calibration report --spec /private/calibration.json --observations /private/observations.json
```

Specification example (all identifiers and hashes are fictional; substitute actual evidence digests):

```json
{
  "schema_version": 1,
  "host": "codex",
  "client_version": "fixture-version",
  "axis": "effort",
  "controls_sha256": "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
  "baseline": {"model": "observed-model", "effort": "high", "strategy": "reviewed"},
  "candidate": {"model": "observed-model", "effort": "medium", "strategy": "reviewed"},
  "cases": [{
    "id": "fixture-a",
    "fixture_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "rubric_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "criteria": ["correct", "no-regression"]
  }],
  "repeats": 1
}
```

Change exactly one axis (model, effort or strategy). The pair describes the owner; keep all other settings fixed and record actual observations. Strategies: single (owner only), directed (director plus owner), reviewed (director, owner and independent reviewer). Evaluation overhead is accounted separately for all strategies. A strategy comparison does not authorize removing a review that is required by risk or policy. Freeze exact task input, primary evidence, rubric, framework commit, host/client/account conditions, tool scope, context and stopping criteria in private fixture/control artifacts. For a strategy experiment define which differences are inherent to the treatment; all unrelated controls stay constant. Use 1–20 cases with distinct fixture digests, 1–3 repetitions. Relabeling an identical fixture cannot increase the case count; distinct digests alone do not prove substantive diversity. The plan alternates proposed arm order; it is not randomization. A plan is not permission to execute or spend tokens.

## Observations

Top level: schema_version 1, plan_sha256 from plan, trials list. Each trial object contains exactly:

- trial_id from the plan; fixture_sha256, rubric_sha256, controls_sha256 matching the frozen inputs.
- evidence_sha256 unique digest of the reviewed private record, approval_ref private producer evaluation reference.
- scope_complete, settings_match, isolation_confirmed (boolean operator assertions).
- status completed/failed/abandoned, criteria object keyed by every predeclared criterion with true/false/null, elapsed_seconds and retries (integer or null).
- phases object with director, owner, reviewer, evaluation. Each phase has input_tokens, cached_input_tokens, output_tokens, reasoning_tokens, total_tokens, requests (nonnegative integers or null). Cache is part of input; reasoning is part of output. Sum all retries, failed calls, coordination and review; explicit zero only for evidenced no-inference phases. A phase outside the chosen strategy must be zero; evaluation is always represented. If the actual workflow differs, mark the trial incomplete rather than pretend it matched.

Retain actual model/effort evidence for every participating phase, elapsed-clock scope, request count evidence (not inferred from counter advances), stop confirmation, and independent rubric evidence privately. The tool validates the supplied declarations, not their provenance. An identical evidence file cannot be reused as a second trial. Do not omit unsuccessful runs. Missing metrics remain null. Do not combine overlapping thread totals. No source contents or native schemas are required in the report.

## Decision gate

The report includes counts of planned, observed and matched trials, acceptance, failed/abandoned runs, and sums/medians with explicit metric coverage. A sum or median is null if any included run lacks that metric. Only propose a further reviewed pilot when all planned trials are present, at least five distinct matched cases exist, both arms pass every mandatory criterion, scope/settings/isolation are confirmed, total usage, retries, requests and duration are observed, candidate aggregate token reduction is at least 20%, and no matched candidate uses more tokens or retries. This deliberately conservative threshold is a lab convention, not a universal definition of sufficient quality, statistical significance or causal effect. Incomplete evidence or rejected quality yields no promotion. Even a passing candidate never changes T1–T4 ranks or native model policy. More diverse fixtures and independent review are needed before any policy change.

Use the update-preview-approval-Doctor procedure at a pinned reviewed commit before native validation. Refresh the actual catalog without editing timestamps or policy. Start with synthetic records and no native inference; a real benchmark requires separate producer approval of scope, limits, review obligations and stop procedure.
