# Context Optimization
Read layers L0 index → L1 current project state → L2 selected role + skill → L3 relevant source excerpts → L4 full material only when indispensable.
Use stable short instructions, FTS5 lexical search or ripgrep, exact code symbol lookup, compact handoff and deltas. Cache only when platform supports it.
Example targets (not hard limits): instructions 800, project state 1200, skills 1600, evidence 3500, response allowance 1800 tokens.
Track actual input, cached input, output, retrievals and correctness. Characters/4 is a rough estimate, not tokenizer-accurate. Measure savings versus a same-task baseline before reporting percentages.

See [CONTEXT_OPTIMIZATION.md](CONTEXT_OPTIMIZATION.md) for the implemented local packer, source manifests, character budgets, delta reports and reproducible synthetic benchmark. Mandatory context is never silently truncated. Actual model tokens and task quality remain unmeasured.
