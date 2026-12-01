# Local AI Engine — optional Ollama adapter

The framework core remains deterministic and needs no model. Use a model only when a semantic task benefits from it. The optional adapter supports advisory summaries, triage, preliminary review and handoff drafts. No execution, tool calls, task transitions, automatic memory writes, cloud fallback, model downloads or API keys.

## Setup

Install Ollama from https://ollama.com/download if desired. Select a locally runnable model whose license and hardware requirements fit your game; download it manually if necessary. The framework does not select or download a model. Model inference uses RAM/VRAM, storage and electricity even when no provider fee applies.

Disable Ollama cloud features using the official setting `disable_ollama_cloud: true` in the existing `~/.ollama/server.json` (merge with your existing configuration, do not overwrite it), or set `OLLAMA_NO_CLOUD=1` for the server process. Restart the server and check the log for `Ollama cloud disabled: true`. Keep the server bound to loopback. See https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features.

The adapter connects only to 127.0.0.1:11434 using direct HTTP; it neither follows redirects nor uses external proxies. It rejects recognizable cloud models and remote metadata in the inventory. These checks and a caller confirmation are **not** proof that a local server cannot forward traffic: verify your trusted server configuration and network isolation before sharing confidential content.

## Use

From the framework checkout:

```bash
python -m tools.studio_local_ai models
```

Choose an exact installed name from the candidate list. After reviewing the context and confirming cloud features are disabled:

```bash
python -m tools.studio_local_ai advise --purpose summarize --model MODEL_NAME --input ../pack.json --pack --confirm-local-only --max-output 512
```

Replace MODEL_NAME with the actual name. The --pack flag sends only the context string from the context engine JSON output, not the entire manifest. Without --pack the input is UTF-8 text. Other purposes: triage, review, handoff. Output is JSON to stdout, not an automatic change to the vault. Review the output before using it. Never count a local preliminary review as independent QA.

## Budgets and measurements

Default maximum input: 12,000 characters, configurable 1,000–48,000. This is not a tokenizer or a guarantee against server-side context truncation. Choose a model/context window that fits; verify that required evidence survived. Default requested generation budget: 512 tokens, configurable 32–2,048. The model is requested to unload after each call (keep_alive=0) to reduce idle memory usage, at the possible cost of reload latency. Timeout configures socket operations, not a guaranteed total wall-clock deadline. Oversized files/responses fail explicitly.

The JSON reports Ollama's prompt_eval_count, prompt_eval_cached_count, eval_count and total_duration when present (duration in nanoseconds); missing measurements are null. A non-stop completion is marked possibly_truncated. Do not infer token savings or task quality from a simulated response.

## Routing policy

1. Deterministic scripts first for inventory, budgets, hashes, state and queue operations.
2. Explicitly requested local advisory inference for semantic condensation, preliminary triage or handoff drafting.
3. Human or separately authorized host agent for decisions and complex implementation. No automatic escalation to paid inference.

## Validation and references

Nine unit tests on mocked HTTP transport and responses. No real Ollama model was executed. Run `python -m unittest discover -s tests -p "test_studio_local_ai.py" -v`.

Official references checked 2026-12-01:
- https://docs.ollama.com/api/chat
- https://docs.ollama.com/api/tags
- https://docs.ollama.com/faq
