# Quickstart (free/offline)

```bash
git clone https://github.com/Pexex/game-studio-pro-max.git
cd game-studio-pro-max
python -m unittest discover -s tests -v
python tools/studio_context.py index vault
python tools/studio_context.py search "contexto"
python tools/studio_context.py pack "projeto" --char-budget 1800
```

- Open `vault/` in Obsidian if you want a visual Markdown interface. Optional.
- Open `core/agents/registry.json` and select the narrowest appropriate role.
- Read `AGENTS.md`, the selected role, and the relevant `.agents/skills/<name>/SKILL.md`.
- Keep non-public projects in a separate private Git repository/vault.
- Your Codex/Claude settings must implement any desired actual subagents; this repository currently defines portable contracts, not a live job scheduler.
- For a new game, copy `vault/08-Templates/Project-State.md` into your private project vault, record decisions and use handoff templates.
