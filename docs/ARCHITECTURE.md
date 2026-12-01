# Architecture
Human Producer → Studio Director → eight domain directors and their specialists. Chief Knowledge Officer and Context Architect report directly to Studio Director. QA reviews implementation independently.
Layers: `AGENTS.md` governance; `core/agents/` role contracts; `.agents/skills/` capabilities; `vault/` local Markdown; `tools/` deterministic scripts; optional platform/MCP adapters.
Pipeline: task → read project index/state → select one or few roles → retrieve relevant skills and snippets → plan/approve → execute on branch → QA → write compact decision and checkpoint.
Source of truth: approved project Markdown. Search caches and generated summaries are disposable. Keep private project knowledge in a separate private vault, not the public repository.
Codex, Claude Code and cloud orchestration support are not identical; portable role definitions do not imply running subagents. Capabilities must be tested per environment.
