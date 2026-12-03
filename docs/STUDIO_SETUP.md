# Studio Setup — project-local installation and diagnostics

Use Python 3.10+ and a framework checkout. No pip packages, paid inference API, client installation, or global configuration. Use three existing directories: framework checkout, game project and private vault. The framework must remain separate from both. An existing vault strictly inside the game is supported with explicit --allow-nested-vault on install, update and doctor; the game cannot equal or be inside the vault. The vault is ordinary Markdown; Obsidian is optional. Keep it out of public repositories. Setup does not check whether the vault is publicly synced.

## Install

From the framework checkout, preview, then repeat with explicit apply:

```bash
python -m tools.studio_setup install --target ../my-game --vault ../private-vault --project my-game --host codex
python -m tools.studio_setup install --target ../my-game --vault ../private-vault --project my-game --host codex --apply
python -m tools.studio_setup doctor --target ../my-game --vault ../private-vault --project my-game
```

Use claude, antigravity, both or all instead of codex. Default pilot installs eight roles per host and associated skills; use --profile all for the full team, or --profile custom --role NAME with selected roles. Write-capable role definitions require explicit --enable-write; this is not a sandbox. Existing host configuration and instructions are never edited. Open the game in the native client and ask the parent session to read STUDIO_START.md. Keep running framework commands from the framework checkout.

Setup creates the missing private 03-Projects/my-game/State.md from the template, preserving an existing note. It records project slug, selection and hashes of files it created in the game-local .studio-install.json manifest, not vault paths or credentials. Identical pre-existing files remain unmanaged; differing files block the entire preflight. The manifest is local bookkeeping, not authenticated ownership.

## Update

After intentionally updating the framework checkout, preview then apply:

```bash
python -m tools.studio_setup update --target ../my-game --vault ../private-vault --project my-game
python -m tools.studio_setup update --target ../my-game --vault ../private-vault --project my-game --apply
```

Update preserves the recorded host/profile/role/skill/write selection. Only managed files whose current bytes match the last installed hash may be replaced. Missing managed files can be restored. User modifications and differing unmanaged files block writes. Retired files are reported and retained, never deleted. Back up/commit the game before updating; reconcile conflicts or retired files manually. Existing legacy studio_install installations are not automatically adopted: identical files remain unmanaged and differing files need explicit manual reconciliation. Do not fabricate a manifest to bypass a conflict.

Writes are per-file, not a transaction. Run with one supervising operator and no concurrent edits. If interrupted, inspect the preview and manifest before retrying; newly created files from an interrupted run may remain unmanaged. No automatic rollback or uninstall. Symlinks below selected roots are refused; this is not a filesystem sandbox.

## Configure budget and native policy

Pass --budget-policy /private/budget.json to install or update to initialize an explicitly chosen local allowance. See [TOKEN_GOVERNOR.md](TOKEN_GOVERNOR.md) for the schema and accounting rules. No arbitrary default allowances; an existing differing policy is never overwritten. Configure native catalog and policy separately as in [NATIVE_MODEL_DISCOVERY.md](NATIVE_MODEL_DISCOVERY.md). Diagnose them with doctor --catalog /private/catalog.json --policy /private/native-policy.json.

Doctor checks Python, optional Git, installation drift, PATH presence of selected clients, state note, budget ledger and optional native policy intersection. Missing clients on PATH may still be usable via GUI. No process is launched, no account/quota verified, no permission granted. A local-checks-passed status does not imply a native session works. See [STUDIO_DIRECTOR_RUNTIME.md](STUDIO_DIRECTOR_RUNTIME.md) and [NATIVE_HOST_BRIDGE.md](NATIVE_HOST_BRIDGE.md) for supervised execution.

Setup blocks all apply operations while the selected project's ledger contains outstanding reservations. Stop and reconcile native sessions first. Managed history is bounded to 300 paths including retained retired files. Do not remove ledger records to bypass the gate.

For client-assisted setup, use [INSTALL.md](../INSTALL.md) and the unified python -m tools.studio install/update/doctor commands. Every preview returns preview_sha256. Pass --apply --confirm-sha256 PREVIEW_SHA256 with the actual reviewed digest to reject changed destinations, selection, generated file hashes, manifest, state note or requested budget. Legacy explicit --apply remains supported for manual use. This is a point-in-time consistency check, not a signature, permission boundary or transaction. The client must obtain real human approval and respect host permissions.

## Reuse an existing nested Obsidian vault

Pass `--allow-nested-vault` on preview, digest-confirmed apply, update and doctor, using the same existing vault directory. The opt-in does not move or copy existing notes or modify Obsidian configuration. It rejects overlap with managed agent/VCS paths, aliases and reparse points along the nested vault path. Setup still only initializes missing State.md and an explicitly requested budget; existing state is preserved. Before approval, inspect Git tracking (including already-tracked files), remote access and sync settings. Neither the installer nor doctor guarantees privacy or changes ignore rules. Keep the same approved vault path across sessions. Use existing vault-relative note paths in required context and declared context directories; wiki links are not automatically expanded by the context pack. Do not duplicate or migrate notes automatically.
