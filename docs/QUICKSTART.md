# Quickstart (free/offline)

Clone the framework and use Python 3.10+. Use an existing game directory and private vault directory (Obsidian optional). Reuse a vault already inside the game with explicit --allow-nested-vault on install, update and doctor after reviewing Git/sync privacy. Keep the framework disjoint.

```bash
git clone https://github.com/Pexex/game-studio-pro-max.git
cd game-studio-pro-max
python -m tools.studio install --target ../my-game --vault ../private-vault --project my-game --host codex
python -m tools.studio install --target ../my-game --vault ../private-vault --project my-game --host codex --apply --confirm-sha256 PREVIEW_SHA256
python -m tools.studio doctor --target ../my-game --vault ../private-vault --project my-game
```

Replace the example paths and host with your own. Preview before applying. Open the game project in your native client and ask it to read STUDIO_START.md and act as Studio Director. The framework checkout remains the CLI location.

- [Installation, updates and diagnostics](STUDIO_SETUP.md)
- [Native model discovery and local policy](NATIVE_MODEL_DISCOVERY.md)
- [Token governor](TOKEN_GOVERNOR.md)
- [Director runtime](STUDIO_DIRECTOR_RUNTIME.md)
- [Native host bridge](NATIVE_HOST_BRIDGE.md)

No client is launched or authenticated by setup. Configure actual permissions, included usage, observed model/effort and local token allowances before reserving a wave. Live native execution remains unverified. Keep private project notes out of public repositories.

Run offline regressions from the framework checkout with python -m unittest discover -s tests -v.

For assisted installation from a local AI coding client, follow [INSTALL.md](../INSTALL.md). Replace PREVIEW_SHA256 with the actual approved preview digest. Run python -m tools.studio --help for the unified command index. All existing module commands remain supported.

Copy-ready prompts: [PT-BR](PROMPTS.md) · [EN](PROMPTS.en.md) · [ES](PROMPTS.es.md).
