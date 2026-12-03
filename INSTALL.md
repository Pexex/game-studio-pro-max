# Install Game Studio Pro Max from your AI coding client

This is a supervised installation guide for Codex, Claude Code and Antigravity with a local terminal and authorized filesystem access. It is not an automatically executed script, plugin marketplace package or instruction to bypass approvals. The framework is free and local-first; native client access and limits are separate.

## Ask your client

Open the game project in the client you intend to use. Paste a request like:

> Install Game Studio Pro Max from https://github.com/Pexex/game-studio-pro-max. Read INSTALL.md from the revision I approve, use the current native client only, and guide me through the setup. Show the preview and ask for approval before applying changes. Do not install paid services or change global permissions.

Use main or another explicitly approved revision. No stable release is implied. Never silently choose a development branch. Review the exact commit and installer source before execution.

## Instructions for the supervising client

1. Confirm the actual current client (codex, claude or antigravity). Do not infer it from model names or PATH. If the client cannot run local commands or access the selected project, explain the limitation and offer manual commands; do not pretend installation occurred.
2. Identify the current game root and ask the human to confirm it, a project slug, an existing private vault directory (reuse it rather than creating a second vault) and a separate framework checkout directory. The framework must remain disjoint from both. If the existing vault is strictly inside the game, explain Git tracking/remote/sync exposure, obtain explicit consent and pass --allow-nested-vault on install, update and doctor. Do not move existing notes, change ignore rules automatically or create a second vault. The game may not be inside the vault, and the vault cannot equal the game root. Default to the pilot profile (eight roles), advisory/read-only role guidance, and only the current host. Ask before enabling write-capable definitions or installing other hosts. Confirm the directories and source revision before creating directories or cloning. Never read unrelated private files.
3. Check Git and Python 3.10+ using local version commands. If missing, explain how to obtain them; do not install dependencies, modify PATH, or elevate privileges without separate approval. Obsidian is optional. Use the canonical repository URL only. Clone into the approved separate checkout, or use an existing checkout after verifying its origin and revision. Never overwrite/reset an existing checkout or pipe remote code into a shell. Use an explicitly approved commit (or reviewed release tag); report the actual commit SHA. Review the local setup, CLI and definition generator before running them.
4. From that checkout, run the preview below with the confirmed paths/host. Use proper shell quoting or an argument array; never interpolate untrusted strings as shell code. Show the user the selected host/profile, directories, counts of new/changed/unchanged files, conflicts, state note, budget status and preview_sha256. Do not apply a blocked preview. If no budget is chosen, leave it unconfigured. Do not invent model identifiers, account entitlements or token allowances.
5. Wait for actual human approval of that preview. Repeat the same command with --apply --confirm-sha256 and the exact preview digest. If it changes, preview again and request new approval. This is a local consistency check, not authenticated authorization. Do not bypass it by calling the legacy installer or writing files yourself. Respect all host permission prompts.
6. Run doctor and report actual exit codes and diagnostics. Distinguish installed definitions from working native agents. Do not launch any subagent, start inference, install MCP globally, change host settings, or test native model execution during setup. If the user wants, explain how to open the game and read STUDIO_START.md in a fresh parent session. Configure native catalog/policy and budget separately before reserving work.
7. For upgrades, verify the existing checkout and approved revision; do not silently pull/reset/merge. Use the update preview and the same digest-confirmed apply flow. Never delete retired files or overwrite a conflict. Stop if there are outstanding reservations. Keep the vault private.

## Commands

From the reviewed framework checkout, replace all placeholders with actual approved paths and host. On Windows use py -3 if necessary; on macOS/Linux use python3 if needed.

```bash
python -m tools.studio install --target "../my-game" --vault "../private-vault" --project my-game --host codex
python -m tools.studio install --target "../my-game" --vault "../private-vault" --project my-game --host codex --apply --confirm-sha256 PREVIEW_SHA256
python -m tools.studio doctor --target "../my-game" --vault "../private-vault" --project my-game
python -m tools.studio --help
```

The second command is only for after approval; never use the literal placeholder. The three directories must exist. For an existing nested vault, use its actual path and add --allow-nested-vault to all three commands, including the digest-confirmed apply. Review tracked/untracked files and remote/sync privacy locally; do not automatically change .gitignore or stage private notes. After setup, use existing vault-relative Markdown paths as explicit context notes and declared context directories; link to existing notes from a newly created State.md only with producer approval. Do not replace existing State.md or copy the knowledge base. For the full team, explicitly choose --profile all; for a custom team, --profile custom --role NAME. See [Studio Setup](docs/STUDIO_SETUP.md), [Quickstart](docs/QUICKSTART.md) and [Architecture](docs/ARCHITECTURE.md).

A Windows/Codex installation with an existing nested vault has been reported by a pilot operator at commit 2ab66e253a2150af19d1efc8047e37c8518192f6; native agent execution remains unverified. The offline installer and command routing are tested independently. No global installation, authenticated approval, automatic rollback, native session control or direct inference API.

For copy-ready prompts for installation, existing vaults, operational configuration, pilot and updates, see [PT-BR](docs/PROMPTS.md), [EN](docs/PROMPTS.en.md), [ES](docs/PROMPTS.es.md).
