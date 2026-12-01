# Game Studio Pro Max

**Free-first, local-first game development studio framework.** Agent job definitions, reusable game design skills, Obsidian-compatible memory and selective context retrieval.

**Repository:** https://github.com/Pexex/game-studio-pro-max

## Current release stage
Foundation — portable **41 agent role contracts** (not yet live subagents), **28 skills**, governance, local Markdown vault, deterministic offline search tool and 4 Python tests. Real Codex/Claude/cloud orchestration and optional MCP plugins are on the roadmap, not guaranteed.

## Core design
Human Executive Producer → Studio Director → eight department directors and specialists. Chief Knowledge Officer manages the Obsidian vault; Context Architect selects minimum relevant context; QA independently reviews material implementation work.

- Free local dependencies: Python 3 (stdlib), Git and Markdown.
- Obsidian optional, no plugin necessary to open the vault.
- No required paid API, cloud subscription, hidden costs or trial credits.
- Only selected `SKILL.md` files are read on demand.
- External sources are cited; do not run imported scripts without review.

## Quickstart
```bash
python -m unittest discover -s tests -v
python tools/studio_context.py index vault
python tools/studio_context.py search "contexto"
python tools/studio_context.py pack "project" --char-budget 1600
```

See [docs/QUICKSTART.md](docs/QUICKSTART.md), [PRD](docs/PRD.md), [architecture](docs/ARCHITECTURE.md), [free tools](docs/FREE_TOOLS.md), [Obsidian](docs/OBSIDIAN.md) and [roadmap](docs/ROADMAP.md).

## Inspiration and license
Game-design skills build on the prior CandleSan study as an evolving design exercise; no claim of full video transcription analysis. The routing architecture also adapts ideas from [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills/tree/main/skills/game-development) (MIT license), detailed in [upstream provenance](docs/UPSTREAM_SKILLS.md).

Game Studio Pro Max content: MIT, see LICENSE. Source material under other licenses must be independently audited before importing.

## Status disclaimer
A role file is a specification, not a deployed agent. Retrieval is offline keyword FTS5, not cloud RAG or paid vector search. Context budgets are approximations until model-specific token instrumentation is integrated.
