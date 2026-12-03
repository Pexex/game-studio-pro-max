# Game Studio Pro Max

[Português (Brasil)](README.md) · **English** · [Español](README.es.md)

![Game Studio Pro Max visual identity](docs/assets/studio-banner.svg)

**An AI-assisted, local-first game development studio using free tools.**

Organize specialists with defined roles, reusable skills, persistent Obsidian-compatible memory and selective context retrieval. The human producer remains in control of decisions.

## Current status

Release candidate in preparation (PRs 5 and 6 merged): 41 role contracts, 40 skills, 45 domains, 73 mechanics, 32 genres, 16 styles and 19 local read-only MCP tools. Includes Markdown tasks/checkpoints, selective context, reviewed memory, native model/effort selection, local budgets, supervised waves, session observations, Godot lab and managed setup.

Live native execution remains unverified. Roles are contracts, not running processes. The framework does not call inference APIs or control client permissions or billing. To try the merged version, use an approved revision of `main`.

## How it works

![Target studio architecture](docs/assets/studio-architecture.svg)

The Studio Director selects a specialist, skills and, for material tasks, a distinct reviewer. The Context Architect and Chief Knowledge Officer support selective context and reviewed memory. The Runtime coordinates proposals and reservations; the producer confirms and the client executes manually.

## Requirements

Git; Python 3 (3.10 or newer recommended) with SQLite FTS5; a terminal. Obsidian, Codex and Claude Code are optional. The core needs no pip packages, API key, Docker or paid service. External AI clients may have their own limits or costs and are not needed to run the local scripts.

## Install from your AI client

Open your game in Codex, Claude Code or Antigravity and ask:

> Install Game Studio Pro Max from https://github.com/Pexex/game-studio-pro-max. Read INSTALL.md at the revision I approve, use only the current client and show the preview before applying. Do not change global permissions or install paid services.

The client needs local terminal and authorized filesystem access. Choose an approved revision before installing. See [assisted installation guide](INSTALL.md). This is not a marketplace plugin or silent installer.

[Prompt library](docs/PROMPTS.en.md) — installation, configuration, pilot, resume and update.

## Manual installation

Clone the repository, review the desired revision and run from the checkout root. Use three existing directories: separate framework, game and private vault. Reuse an existing vault inside the game with `--allow-nested-vault` on install, update and doctor after reviewing Git/sync privacy.

```bash
python -m tools.studio install --target ../my-game --vault ../private-vault --project my-game --host codex
python -m tools.studio install --target ../my-game --vault ../private-vault --project my-game --host codex --apply --confirm-sha256 PREVIEW_SHA256
python -m tools.studio doctor --target ../my-game --vault ../private-vault --project my-game
python -m tools.studio --help
```

Replace the hash with the approved preview digest. Choose `claude`, `antigravity` or `all` as needed. On Windows use `py -3` if necessary; on Linux/macOS use `python3`. Pilot profile by default; `--profile all` installs the full team. Open the game in the client and ask it to read STUDIO_START.md and act as Studio Director.

[Quickstart](docs/QUICKSTART.md) · [Setup and updates](docs/STUDIO_SETUP.md) · [Runtime](docs/STUDIO_DIRECTOR_RUNTIME.md) · [Native handoff](docs/NATIVE_HOST_BRIDGE.md)

## Supervised workflow

![Supervised workflow](docs/assets/studio-workflow.svg)

The diagram shows the supervised workflow. Runtime integrates proposals, reservations and inspections; native handoffs and approvals remain manual.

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

[Native Telemetry](docs/NATIVE_TELEMETRY.md) — offline Codex usage evidence inspection (candidate).
