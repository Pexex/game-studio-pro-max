# Game Studio Pro Max

[Português (Brasil)](README.md) · **English** · [Español](README.es.md)

![Game Studio Pro Max visual identity](docs/assets/studio-banner.svg)

**An AI-assisted, local-first game development studio using free tools.**

Organize specialists with defined roles, reusable skills, persistent Obsidian-compatible memory and selective context retrieval. The human producer remains in control of decisions.

## Current status

Early MVP: 41 agent role contracts (not running agents), 40 skills and deterministic routing across 45 domains. Local SQLite FTS5 text search and context packing. The local Markdown task lifecycle records approvals, submissions and reviews through a CLI. Native orchestration, MCP and concurrent synchronization remain under development. The local queue sorts priorities and blocks tasks with unfinished dependencies. Local checkpoints preserve summaries, decisions and evidence; resuming detects task changes and checks current blockers. The context engine adds a lightweight skill catalog, character budgets, source manifests, deduplication and version comparison. The installer generates native agent definitions and selected skills per project for Codex and Claude Code; client execution still needs validation. The Studio MCP Hub exposes read-only local project tools for tasks, checkpoints, skills and notes. It makes no model inference calls. The Studio Plugin Registry recommends tools by role and capability, checks local availability, and keeps external integrations disabled by default. All 41 roles have specialized contracts; the parent session coordinates the other 40 through explicit routes. A library of 73 reusable mechanic patterns and 32 genre templates with suggested teams and tests. The Mechanics Composer combines patterns, reports dependencies and review questions, and produces a proposed GDD outline. The expanded library contains 73 mechanics, 32 genre templates and 16 experience styles. The Game Design Atlas searches paginated metadata; the Composer combines multiple genres, records mechanic provenance and includes style principles and review prompts. The anti-pattern library offers 16 review cards; the Simulation Lab includes three deterministic combat, stamina and economy models. Simulation Lab now includes six models and one-parameter sensitivity sweeps, including weighted loot with hard pity, progression and cooldown. The advanced lab compares combat builds and calculates ideal projectile trajectories with net clearance checks. The implementation library includes a first Godot candidate pack with five GDScript components, a training demo and unexecuted headless checks. The implementation library now has nine Godot component candidates, including platformer and inventory.

To preview new PR features before merging, use `git switch feat/godot-platformer-inventory`.

The framework uses the selected client's native intelligence and subagents. It makes no direct inference API calls, requires no model API keys, and includes no separate AI server. The installer now also generates native Antigravity configuration without launching the client. Live execution in all three environments still needs validation.

## How it works

![Target studio architecture](docs/assets/studio-architecture.svg)

The Studio Director selects a specialist, skills and, for material tasks, a distinct reviewer. The Context Architect and Chief Knowledge Officer are planned support roles for context and memory; the complete automated workflow is not implemented yet.

## Requirements

Git; Python 3 (3.10 or newer recommended) with SQLite FTS5; a terminal. Obsidian, Codex and Claude Code are optional. The core needs no pip packages, API key, Docker or paid service. External AI clients may have their own limits or costs and are not needed to run the local scripts.

## Installation

```bash
git clone https://github.com/Pexex/game-studio-pro-max.git
cd game-studio-pro-max
```

On Windows use `py -3` instead of `python` if needed. On Linux/macOS use `python3` when `python` is unavailable. Run commands from the repository root.

Clone the repository and use the main branch. The installer runs locally without model calls.

Check that your Python SQLite build supports FTS5:

```bash
python -c "import sqlite3; c=sqlite3.connect(':memory:'); c.execute('CREATE VIRTUAL TABLE t USING fts5(content)'); print('FTS5 OK')"
python -m unittest discover -s tests -v
```

## Quickstart

1. **Set up the vault.** Open `vault/` as an Obsidian vault (optional). For a private game, create a separate vault and copy `vault/08-Templates/Project-State.md` and the other templates. Never publish private data to the public repository.

2. **Index and retrieve context.** These examples use the repository's sample vault; the local index is stored in `.cache/`.

```bash
python tools/studio_context.py index vault
python tools/studio_context.py search "project"
python tools/studio_context.py pack "project" --char-budget 1800
```

3. **Plan a task.** The router returns JSON with an owner, skills, paths, reviewer (if requested) and `proposed` status.

```bash
python tools/studio_director.py "Prototype a beach tennis serve" --domain 3d --acceptance "Repeatable movement and collision" --material
```

4. **Execute under supervision.** Review the plan, approve material changes, load only the listed files, perform the task and record tests. Use `vault/08-Templates/Handoff.md` and `Decision.md` to share decisions.

## Using Codex, Claude Code and Antigravity

To install in your game, replace `../my-game` with the existing project directory. Preview changes first, then apply:

```bash
python -m tools.studio_install detect
python -m tools.studio_install install --host all --target ../my-game
python -m tools.studio_install install --host all --target ../my-game --apply
```

Open the target project and ask the client to read `STUDIO_START.md` and act as Studio Director. The installer does not modify permissions or run models.

Open the repository in your client and ask it to read `AGENTS.md` (Codex) or `CLAUDE.md` (Claude Code), the game vision and current state. Use the router and load the selected contracts and skills. The instruction file does not install or launch subagents automatically. In cloud environments, clone or sync only the authorized vault and use manual handoffs when native support is unavailable.

```text
Act as Studio Director. Read AGENTS.md and the project state. Select a domain and the smallest relevant skill set. Propose a plan with acceptance criteria, wait for my approval before material changes, and record QA evidence. Use free tools only.
```

## Supervised workflow

![Supervised workflow](docs/assets/studio-workflow.svg)

The diagram shows the intended process; currently routing and local retrieval are separate scripts and handoffs are manual.

## Context efficiency and privacy

Start with the index and game state. Retrieve only relevant notes, load skills on demand and share short handoffs. `--char-budget` limits characters, not actual tokens. There are no paid embeddings or measured percentage-saving claims. Keep the private vault and index local; do not put secrets in prompts or Git.

## Project structure

```text
game-studio-pro-max/
├── AGENTS.md
├── CLAUDE.md
├── core/agents/         # 41 role contracts + registry
├── .agents/skills/      # 40 SKILL.md files
├── vault/              # Markdown / Obsidian
├── tools/              # Offline Python CLI
├── tests/              # unittest
├── docs/               # Architecture, governance, diagrams
├── README.md           # PT-BR
├── README.en.md        # EN
└── README.es.md        # ES
```

## Documentation

[PRD](docs/PRD.md) · [Architecture](docs/ARCHITECTURE.md) · [Free tools policy](docs/FREE_TOOLS.md) · [Obsidian](docs/OBSIDIAN.md) · [Routing](docs/DIRECTOR_WORKFLOW.md) · [Task lifecycle](docs/TASK_LIFECYCLE.md) · [Task scheduler](docs/TASK_SCHEDULER.md) · [Session checkpoints](docs/SESSION_CHECKPOINT.md) · [Context optimization](docs/CONTEXT_OPTIMIZATION.md) · [Native adapters](docs/NATIVE_ADAPTERS.md) · [Antigravity](docs/ANTIGRAVITY.md) · [Studio MCP Hub](docs/STUDIO_MCP.md) · [Tool registry](docs/PLUGIN_REGISTRY.md) · [Advanced Game Design](docs/DESIGN_SKILLS.md) · [Professional Roles](docs/PROFESSIONAL_ROLES.md) · [Mechanics and genre templates](docs/MECHANICS_LIBRARY.md) · [Mechanics Composer](docs/MECHANICS_COMPOSER.md) · [Game Design Atlas](docs/GAME_DESIGN_ATLAS.md) · [Design Anti-patterns](docs/DESIGN_ANTI_PATTERNS.md) · [Simulation Lab](docs/SIMULATION_LAB.md) · [Combat & Physics Lab](docs/COMBAT_PHYSICS_LAB.md) · [Implementation Library](docs/IMPLEMENTATION_LIBRARY.md) · [Roadmap](docs/ROADMAP.md) · [Provenance](docs/UPSTREAM_SKILLS.md)

## Contributing and license

Open an issue or pull request with scope, test evidence and sources. Original code and documentation are MIT licensed. Game design skills draw on a partial CandleSan study; no claim of complete transcript analysis. The routing architecture adapts concepts from Agentic Awesome Skills with documented attribution.

[CandleSan](https://www.youtube.com/@candlesan) · [Agentic Awesome Skills](https://github.com/sickn33/agentic-awesome-skills/tree/main/skills/game-development) · [MIT LICENSE](LICENSE)

## Pilot protocol

[Integration Kit](docs/INTEGRATION_KIT.md) · [Pilot protocol](docs/PILOT_PROTOCOL.md)
