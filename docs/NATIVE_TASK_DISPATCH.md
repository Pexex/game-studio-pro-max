# Native Task Dispatcher — candidate

The director selects a role, approved task, host, complexity and risk. The dispatcher connects the existing task registry, intelligence router, native model catalog, private policy and context packer. It returns a preview, never starts a native session or changes task state.

## Gates

- Owner handoff requires a task already in_progress after the authorized producer approval and owner start transitions. Review handoff requires submitted status and a distinct designated reviewer. Dependencies must be done.
- Material/high-risk work must have an independent reviewer. Two failed attempts stop routing (failure count is caller supplied, not automatically tracked).
- Native pair must be selected from fresh observed catalog plus operator-approved policy. No eligible pair, stale data, or missing policy blocks preparation. Host confirmation is still mandatory.
- Context contains only the active role contract, approved plan skills, framework policy, task brief/acceptance and explicit project notes. Required sources exceeding the character budget cause refusal; optional sources can be omitted. Review requires explicit evidence notes selected by the director; the dispatcher cannot judge their completeness.
- Scope defaults to read-only advisory. For an implementation owner in the existing writer-role list, an optional write_paths array in the plan **before human approval** can enumerate up to 30 exact relative project files. No glob, hidden path, absolute path or traversal. The caller cannot extend write scope through MCP. This is a proposal, not a sandbox; enforce actual boundaries in host tooling and review diffs separately. Tasks without explicit approved paths cannot edit.
- Task, context, catalog and policy digests bind the preview to its inputs. Rebuild and compare immediately before dispatch, and confirm freshness and real authority. Digests are not signatures; task actors and classification are not authenticated.

## Native application preview

Codex: existing gspm-role with requested model and model_reasoning_effort. Claude Code: existing gspm-role with requested model and effort. The fields are a preview of native configuration concepts, **not tool call JSON**. Use the running client's actual spawn interface. Existing custom role definitions, client version, managed settings or environment variables can override settings. Verify both effective values. Antigravity: manual native handoff with the requested pair; no assumed invocation API. If a client cannot apply the requested pair, stop or transfer manually in the same native host with explicit approval.

Sources: [Codex subagents](https://developers.openai.com/codex/subagents), [Claude Code custom subagents](https://code.claude.com/docs/en/sub-agents), reviewed 2026-12-02. No native invocation tested. No API credentials, extra subscription, persistent model variants, global settings edit or automatic launch.

## CLI

```bash
python -m tools.studio_dispatch --vault /private/vault --project demo --task TASK-00000000000000000000000000000000 prepare --host codex --complexity standard --risk low --operation implement --required-note State.md --catalog /private/catalog.json --policy /private/policy.json
```

Use the actual task ID. For an independent review use --phase review and select current evidence. Save the preview locally as private UTF-8 JSON if needed. Pass only the contract, instructions and context.context to the selected native agent, not unused route metadata, duplicate manifest or full parent history. The native agent may still load host-managed system and tool context beyond the indicated character budget. Never transmit raw private context through a public repository. If a pack is too large, split the task or obtain approval for a revised plan; do not remove mandatory acceptance criteria.

MCP studio_dispatch uses the server's startup-bound native catalog and policy, task ID, host, complexity, risk, required_notes and optional phase/operation/failures/cross_domain/uncertain/optional_notes. Existing 32,000-byte result ceiling remains; prefer CLI if full private packet exceeds that ceiling. MCP stays read-only.

## Result contract

Return JSON with dispatch_id, status (completed/partial/blocked), summary, files (exact modified paths, empty if none), evidence (actual checks and references), decisions, blockers, next_step, actual_model, actual_effort and usage. Observed model and effort are strings or null; usage has input_tokens, output_tokens, cached_input_tokens, reasoning_tokens, total_tokens, each integer or null. Use host definitions; never sum cached/reasoning subsets into totals a second time or invent values. File/evidence/decision/blocker lists contain up to 30 strings each. No private chain of thought required. Output character target is advisory and includes JSON structure.

```bash
python -m tools.studio_dispatch --vault /private/vault --project demo --task TASK-00000000000000000000000000000000 inspect --packet /private/packet.json --result /private/result.json
```

Inspect before changing the task status. Refuses changed task digest or inconsistent packet. Flags missing/mismatched reported model/effort, claimed changes outside write paths, incomplete claimed completion and oversized result. Does not verify actual file diffs, test output, policy freshness after execution, native model telemetry or acceptance. A structurally good result is only a candidate for human review. Apply task transitions separately using actual producer/owner/reviewer approvals and evidence. Unknown usage remains null. Results are not persisted automatically; use checkpoints and task evidence privately.

## Efficiency rules

Do not fork parent history; prefer one owner per bounded task. Do not delegate tiny deterministic work. Avoid loading reviewer context during implementation. Use concise evidence references rather than transcripts. Keep mandatory review and quality checks even if they cost more. No measured token savings yet; ledger and automatic budget enforcement are future work.

## Optional automatic context

Use --auto-context or MCP auto_context: true to rank optional notes only inside plan-declared context_note_roots. Plan required_context_notes are always merged into the mandatory list. Existing approved skills remain mandatory; new skill suggestions require plan approval. See [Smart Context Router](SMART_CONTEXT_ROUTER.md).

## Token accounting

If the project has .studio-budget/policy.json, dispatcher automatically previews admission and binds the allowance and attempt number to the packet. Explicitly reserve before native invocation and settle after it using the local CLI. No MCP mutation or native hard cap. See [Token Governor](TOKEN_GOVERNOR.md).
