# Obsidian vault guide
Open `vault/` as an Obsidian vault; no plugin required. Keep project-private notes outside this public GitHub repository.
00-Studio: index. 01-Knowledge: reusable principles. 02-Research: references with provenance. 03-Projects: per-game state. 05-Decisions: accepted ADRs. 07-Agent-Memory: factual checkpoints. 08-Templates: handoffs and decisions. 09-Context-Index: retrieval guide.
No mandatory Dataview, Smart Connections, REST API or paid embedding provider. Autoindex local files using stdlib tools; cache SQLite outside Git.

## Reviewed shared memory

See [Shared Memory Engine](SHARED_MEMORY.md). Each project has a machine-managed Markdown registry, separate from ordinary note search. Only reviewed active memory is available to MCP and explicit required-memory context. Keep private registries out of Git.
