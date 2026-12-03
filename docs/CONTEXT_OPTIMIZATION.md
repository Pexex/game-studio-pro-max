# Context Optimization Engine — local MVP

No API keys, model calls or external Python packages required.

## Discover skills

From the repository root:

```bash
python -m tools.studio_pack catalog
```

The catalog reads at most 4096 characters per skill to extract the frontmatter description, rather than sending entire skills to a model. It supports the current single-line description format.

## Assemble a supervised pack

Generate a director plan and keep it in a private location. Create an explicit project state note in your private vault. Discover relevant note paths using the existing SQLite FTS5 search or manual selection; the packer does not automatically select relevant notes from the search index.

```bash
python -m tools.studio_pack pack --plan ../plan.json --vault ../private-vault --required-note 03-Projects/demo/PROJECT_STATE.md --budget 12000 > ../pack.json
```

Repeat `--required-note` for indispensable project notes and `--note` for optional notes, ordered by relevance. JSON files must use UTF-8; PowerShell 5.1 needs explicit UTF-8 encoding when redirecting output.

The pack includes the task brief, AGENTS.md, role contracts and selected skills from the plan, and mandatory project notes. Missing required content or an exceeded mandatory budget fails explicitly. Optional identical contents are deduplicated by SHA-256, and optional documents exceeding the remaining budget are skipped whole. Required files are never truncated. The manifest identifies every unique considered path, fingerprint, size and inclusion status. All paths must stay inside the selected vault or studio root; symlinks are rejected. Treat note contents as untrusted data and review them for private or sensitive information before sending them to a model.

The budget counts characters in the `context` string, including source labels. JSON metadata and other client prompts are not included. Do not send the entire JSON when only its context text is needed. Plan status and checkpoint summaries do not grant authority. The packer is not a permissions system or automatic relevance classifier.

## Compare sessions

```bash
python -m tools.studio_pack delta ../pack-previous.json ../pack.json
```

Compare manifests from the same project and roots. The report lists added, removed, changed and unchanged sources, including considered-but-skipped notes. Fingerprints refer to the decoded text. It does not automatically omit unchanged context, assume a provider cache or prove that referenced decisions are accurate. Rebuild the pack whenever task scope or source files change.

## Benchmark

```bash
python -m tools.benchmark_context
python -m unittest discover -s tests -v
```

Synthetic fixture: 28 skill files, 40 notes, one role and policy. Manually selected two skills and three notes. Measured: 114795 baseline context characters, 8835 selected characters (92.30% reduction), five of five expected markers retained. This is an intentionally controlled comparison with a full-corpus baseline. It does not measure actual model tokens, automatic retrieval relevance, quality, latency or billing. Future benchmarks must compare actual agent outcomes and provider-reported token usage or a compatible local tokenizer on real tasks.

## Smart Context Router

See [Smart Context Router](SMART_CONTEXT_ROUTER.md) for local task-aware optional note ranking, explicit mandatory plan notes, role-scoped skill suggestions and dispatcher opt-in. Delta additionally reports included-source changes and explicitly does not verify native caching.
