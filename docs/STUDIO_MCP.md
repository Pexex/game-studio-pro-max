# Studio MCP Hub — local read-only MVP

The MCP Hub gives native AI clients direct access to deterministic studio tools. It is **not an inference API**. It never invokes a language model, requires no API keys, does not listen on a network port and needs only Python's standard library. Tool responses may be sent to the selected client's model by that client: review the vault and client privacy settings first.

## Before connecting

- Use Python 3.10+ and an existing private vault with the selected project directory `03-Projects/<slug>/`.
- Keep only notes that are appropriate to expose to your chosen client in that project. Task and checkpoint records are available through dedicated tools.
- Use the existing task CLI to create plans/tasks and obtain actual producer approval. The MCP server does not create or change records.
- Replace every example absolute path and project slug with your own. Use forward slashes for Windows paths in JSON/TOML, or escape backslashes. Do not commit personal paths or private vault data to a public repo.

## Configure the native client manually

Use a trusted local Python executable and the absolute path to the framework's `tools/studio_mcp.py`. The process accepts `--vault` and `--project` only at launch, not from a tool call.

### Codex

Merge the following new entry into your existing trusted project's `.codex/config.toml` or the appropriate client configuration. Do not replace the file.

```toml
[mcp_servers.game_studio]
command = "/absolute/path/to/python"
args = ["/absolute/path/to/game-studio-pro-max/tools/studio_mcp.py", "--vault", "/absolute/path/to/private-vault", "--project", "demo"]
```

### Claude Code

From the game project's working directory, register a local-scoped server (not shared in Git):

```bash
claude mcp add --transport stdio --scope local game-studio -- /absolute/path/to/python /absolute/path/to/game-studio-pro-max/tools/studio_mcp.py --vault /absolute/path/to/private-vault --project demo
```

Quote actual paths that contain spaces. Check `claude mcp list` and approve only trusted tools. Alternatively use the `mcpServers` JSON entry below in a private client configuration.

### Antigravity

In the CLI workspace, merge the following entry under `mcpServers` in `.agents/mcp_config.json`. For the App/IDE use its MCP configuration interface and the same local stdio server command/arguments. Do not overwrite existing entries. Exclude machine-specific config from public Git.

```json
{
  "mcpServers": {
    "game-studio": {
      "command": "/absolute/path/to/python",
      "args": [
        "/absolute/path/to/game-studio-pro-max/tools/studio_mcp.py",
        "--vault", "/absolute/path/to/private-vault",
        "--project", "demo"
      ]
    }
  }
}
```

Restart or refresh the native client's MCP discovery as appropriate. Ask its main session to read STUDIO_START.md and use only the relevant read-only Studio tools. The framework installer does not alter MCP configuration or enable the server automatically.

## Eleven tools

| Tool | Purpose |
|---|---|
| studio_queue | Paginated task list; optional ready-only filter |
| studio_task | Task plan, current blockers, last three events and total event count |
| studio_resume | Checkpoint plus current state, live blockers and stale indicator |
| studio_catalog | Paginated skill descriptions without full skill bodies |
| studio_search | Literal-word matching in ordinary project Markdown notes |
| studio_context | Budgeted context pack from a saved task plan and explicit project notes |
| studio_atlas | Search mechanic, genre and style metadata |
| studio_compose | Propose mechanics, dependencies, review decisions and roles/skills |
| studio_integrate | Propose Godot reference reuse and report historical evidence |
| studio_reference | Read a selected framework pattern, genre, style, skill or role by ID |
| studio_intelligence | Recommend a task-specific native model capability and reasoning profile |

For studio_context, use an actual task_id and required_notes paths relative to the selected project directory, e.g. PROJECT_STATE.md. Optional notes use optional_notes; the character budget is 1,000–16,000 (default 12,000). Required content is not silently truncated. The pack is not an approval.

Search is deliberately simple: up to 12 unique case-folded query words, substring matching ranked by number of matched words, up to 10 excerpts of 600 characters; no semantic retrieval or model embeddings. At most 250 Markdown candidates are scanned; notes above 65,536 bytes are skipped with a count. Explicit context notes above this limit are refused. Hidden paths, Tasks and Checkpoints are excluded from ordinary note search. The task queue and catalog use pages of up to 30 items. The tool result JSON text is capped at 32,000 UTF-8 bytes; excessive results return an error rather than a partial authorization. The character budget does not count the entire MCP envelope or actual model tokens.

## Security and compatibility

The server uses newline-delimited JSON-RPC over stdin/stdout, with initialize/initialized, ping, tools/list and tools/call. It negotiates the legacy MCP revisions 2024-11-05 through 2025-11-25. It does not implement the 2026 stateless lifecycle or all optional features. There is no remote HTTP server, resources, sampling, shell tool, approval, task mutation, or generic filesystem tool. Host support for legacy negotiation must be verified.

Path checks reject traversal and symlinks in ordinary notes and project task/checkpoint paths. This is a trusted-local-writer design, not a sandbox or authentication system. Do not allow untrusted concurrent filesystem changes, keep secrets out of project notes, and configure operating-system and host permissions independently. Read-only annotations do not prevent the host from having other tools with write access. The framework's human approval workflow still relies on honest actor assertions at the separate CLI boundary.

Run `python -m unittest discover -s tests -p "test_studio_mcp.py" -v`. Tests include a real stdio subprocess exchange with a fixture client, not live Codex/Claude/Antigravity verification.

References consulted 2026-12-01:
- https://modelcontextprotocol.io/specification/2025-11-25/basic/transports
- https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle
- https://modelcontextprotocol.io/specification/2025-11-25/server/tools
- https://developers.openai.com/codex/mcp
- https://code.claude.com/docs/en/mcp
- https://antigravity.google/docs/mcp

## Design library workflow (MCP 0.2.0 candidate)

Call studio_atlas with {"kind":"mechanics","query":"inventory"}. Then studio_compose with {"mechanics":["crafting"],"add_dependencies":true}. For Godot reference implementations use studio_integrate with the same selection. These are proposals only. Default view tasks returns five rows (maximum ten); view reviews returns missing dependencies, mechanic/style tensions and style gates; view resources returns role/skill/pattern references and, for Godot, component files, reference tests, demos, shared components and changed evidence files. Repeat the same selection, pass returned sha256 as expected_sha256, change view or use next_offset. A changed proposal is refused; the hash identifies proposal data, not every source byte. Atlas is metadata-only, pages up to 30. No free-form task text interpreted.

For one document use studio_reference with {"kind":"mechanics","id":"inventory","chars":4000}. Kinds: mechanics, genres, styles, skills, roles. Accepts IDs, not paths. Catalog mapping must match the fixed directory; skills resolve to their own SKILL.md, roles must be registered. At most 65,536 bytes per document and 6,000 characters per page (default 4,000). Continue with next_offset and expected_sha256; a changed document is refused. Digest is of original bytes. All new tools retain the 32,000-byte response ceiling. If a page is too large, reduce limit or chars. No arbitrary file read, execution, automatic vault preload or task approval. Historical Godot evidence is not a target compatibility guarantee. No new tool execution or live host validation yet; validation intentionally deferred.

See [Adaptive Intelligence](ADAPTIVE_INTELLIGENCE.md) for the advisory routing policy. No model is launched or configured by MCP.

## Native catalog binding (MCP 0.4.0 candidate)

Optional startup arguments --native-catalog and --native-policy bind operator-selected private JSON files; both are required together. studio_intelligence reads those files without spawning the host, rejects caller inventory overrides and intersects fresh picker metadata with the local authorized model/effort policy. See [Native model discovery](NATIVE_MODEL_DISCOVERY.md). No automatic execution, permissions or inferred account entitlement.

## Native task handoff (MCP 0.5.0 candidate)

studio_dispatch prepares a task-scoped owner or review packet using the server's operator-bound model catalog/policy and explicit notes. Requires in_progress or submitted task respectively; no writes, execution, transitions or policy overrides. Twelve tools total. See [Native Task Dispatcher](NATIVE_TASK_DISPATCH.md) for the CLI result inspector, limitations and native confirmation gates.

## Smart Context Router (MCP 0.6.0)

Thirteen read-only tools. studio_context_route proposes role-scoped skill additions and ranked optional project note paths from declared directories; no note bodies. studio_dispatch accepts optional auto_context; studio_context and studio_dispatch preserve plan required_context_notes. No task mutation, inference or native cache claim. See [Smart Context Router](SMART_CONTEXT_ROUTER.md).

## Token Governor (MCP 0.7.0)

Fourteen read-only tools. studio_budget reports configured allowances and aggregate reported/held usage, optionally for a task. studio_dispatch checks configured project budget and prior failures. Reservations and settlements are explicit local CLI operations only. See [Token Governor](TOKEN_GOVERNOR.md).

## Shared Memory (MCP 0.8.0)

Fifteen read-only tools. studio_memory returns approved active project claims with evidence references and provenance; no proposal or approval mutation. Context packer preserves explicitly required memory IDs, refusing superseded or unapproved IDs. See [Shared Memory](SHARED_MEMORY.md).

## Parallel Orchestration (MCP 0.9.0)

Sixteen read-only tools. studio_parallel previews a bounded wave of started tasks using declared read/write scopes, outstanding reservations and aggregate local budget. No reservation, task transition or launch. See [Parallel Orchestration](PARALLEL_ORCHESTRATION.md).

## Adaptive Optimization (MCP 0.10.0)

Seventeen read-only tools. studio_optimization compares reviewed task-level observations by declared evaluation group. No policy change or model invocation. See [Adaptive Optimization](ADAPTIVE_OPTIMIZATION.md).

## Director Runtime (MCP 0.11.0)

Nineteen read-only tools. studio_runtime_status reports suggested next actions, scheduler and accounting. studio_runtime_wave takes a bounded request_json string and uses the operator-bound catalog/policy to preview an explicit wave; returns summary only. No writes, reservation or settlement via MCP. See [Studio Director Runtime](STUDIO_DIRECTOR_RUNTIME.md).
