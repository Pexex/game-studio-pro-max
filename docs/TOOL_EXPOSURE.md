# Tool Exposure Optimizer — framework MCP scope

The framework MCP server now supports an explicit per-process allowlist. This is actual server-side filtering: omitted tools are absent from tools/list and rejected by tools/call, including the internal call method. Default behavior remains the complete 19-tool read-only server. An explicit empty set exposes no tools. This does not alter other MCP servers, native shell, built-in tools, plugin permissions or model-visible definitions outside this process.

## Preview and use

```bash
python -m tools.studio mcp --describe-tools
python -m tools.studio mcp --describe-tools --tool studio_budget
python -m tools.studio mcp --describe-tools --no-tools
python -m tools.studio mcp --vault /private/vault --project demo --tool studio_reference --tool studio_atlas
```

The last command starts the existing stdio server with the selected tools only; configure its invocation in an authorized isolated client configuration, not in a live shared server. Use repeated --tool with exact names, or --no-tools, never both. Unknown and duplicate names fail closed. The preview does not open a vault or start a server. It reports names, canonical UTF-8 JSON schema payload bytes and SHA-256. Bytes removed from this payload are not measured native tokens or proven request savings.

Choose the subset from the task's necessary evidence. Controller-only administration (queue, budget, routing, dispatch and runtime) can remain with the controller. Do not remove tools necessary for independent evidence; use a complete compact brief where sufficient. Do not enable new tools or permissions just to obtain a smaller schema.

## Native client controls — documented, not verified on installed clients

- [Codex configuration](https://developers.openai.com/codex/config-reference): MCP server entries support enabled, enabled_tools and disabled_tools. These are server-level controls, not proof of per-child built-in tool filtering. Check effective scope and inheritance for the installed version.
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents): custom subagents can specify tools and disallowedTools. Verify inherited and mandatory capabilities. Existing generated role definitions are not modified by this module.
- [Antigravity MCP](https://antigravity.google/docs/mcp): server entries support enabledTools, disabledTools and lazy/eager loading. Lazy loading can reduce upfront schema volume but may add a discovery request. Verify the installed surface and version.

Never treat a tool allowlist as a filesystem sandbox or a cost cap. Do not modify a global config, turn off permission checks, remove a shared controller tool or edit installed role files automatically. If a separate isolated scope cannot be verified, report the limitation and retain the existing safe workflow. Host tool overhead must be measured in a later controlled native test.

## Read-only native diagnosis

Inspect the installed client/version, documented configuration schema and selected existing pilot records with local deterministic tools. Report the names/categories of exposed tools and compact serialized byte counts where observable (no schemas, arguments, prompts, credentials or private content in public reports). Separate built-in, MCP and plugin tools; distinguish global, project, role and invocation scope. Identify whether an isolated worker can receive a smaller set without affecting the controller, and whether filtering hides schemas or merely denies execution. Do not launch new agents, modify configuration, contact paid APIs or change the game. Report unverified controls as unknown and propose an isolated future test for approval.
