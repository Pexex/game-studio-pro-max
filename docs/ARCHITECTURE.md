# Architecture
Human Producer → Studio Director → eight domain directors and their specialists. Chief Knowledge Officer and Context Architect report directly to Studio Director. QA reviews implementation independently.
Layers: `AGENTS.md` governance; `core/agents/` role contracts; `.agents/skills/` capabilities; `vault/` local Markdown; `tools/` deterministic scripts; optional platform/MCP adapters.
Pipeline: task → read project index/state → select one or few roles → retrieve relevant skills and snippets → plan/approve → execute on branch → QA → write compact decision and checkpoint.
Source of truth: approved project Markdown. Search caches and generated summaries are disposable. Keep private project knowledge in a separate private vault, not the public repository.
Codex, Claude Code and cloud orchestration support are not identical; portable role definitions do not imply running subagents. Capabilities must be tested per environment.

## Native-host inference boundary
The human chooses Codex, Claude Code or a supported native environment such as Antigravity. The host alone owns model selection, inference, execution and account billing. The framework contains role contracts, skills, deterministic CLI, Markdown memory and optional local tool interfaces. It does not implement an inference client, direct model API calls, API key handling, model downloads or fallback to paid inference. MCP, if added, exposes deterministic tools, not a model provider. Antigravity workspace agent and skill generation is implemented using official native formats; live execution and permission behavior remain unverified.
