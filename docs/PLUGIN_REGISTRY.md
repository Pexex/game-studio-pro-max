# Studio Plugin Registry — advisory MVP

The registry helps the Studio Director choose external tools by role and explicitly requested capability. It contains eleven candidates. It is not a plugin marketplace, automatic installer, permission system, verified MCP connector, or inference provider. All entries start disabled and selection never grants authorization.

## Use

Run from the framework checkout:

```bash
python -m tools.studio_plugins catalog
python -m tools.studio_plugins doctor
python -m tools.studio_plugins select --role gameplay-programmer --capability game-engine --capability game-tests
python -m tools.studio_plugins select --role concept-artist --capability 3d-assets
python -m tools.studio_plugins select --role chief-knowledge-officer --capability knowledge-ui --include-review
```

The catalog provides IDs, capabilities, eligible departments, official links and policy classifications. The selector uses the canonical agent registry and reports unmatched capabilities instead of silently expanding the department scope. The doctor checks executable availability in PATH, optionally Python package presence for Playwright, and actual FTS5 support in an in-memory SQLite database. It never launches external applications, downloads browsers, installs packages, accesses credentials or uses the network.

Executable detection is not proof of a compatible version, working connector, available browser, authenticated account or an approved installation. GUI apps may not appear in PATH. Absence means not detected, not necessarily absent.

## Policy

- local-open: free/open-source software intended for local use; verify version, license and any optional services before adoption.
- terms-review: proprietary or terms-dependent tool; excluded from selection by default.
- hosted-review: hosted tool with free and paid offerings; excluded by default. Check quotas, billing, and privacy.
- include-review: explicitly show review-dependent candidates. Does not activate them or authorize costs.

Local candidates: Git, SQLite FTS5, ripgrep, Godot, Blender, Krita, Inkscape, Audacity, Playwright. Obsidian and GitHub are optional review-dependent candidates; Markdown files and local Git remain sufficient without them. Official license/terms links are in the catalog. Godot, Blender, Krita and GitHub license/plan references were reviewed on 2026-12-01; recheck all tools when adopting them, including third-party plugin licenses and terms.

## Integration workflow

1. Determine the actual task and required capability; prefer built-in deterministic tools.
2. Ask the selector for a shortlist for the relevant role.
3. Review the tool's official documentation, costs, privacy, version, and permissions.
4. Obtain producer approval and configure the relevant native client manually.
5. Verify with a scoped smoke test. Never infer MCP compatibility from executable presence.

The registry is an advisory CLI, not exposed as an MCP tool yet. The existing Studio MCP Hub remains read-only with six tools. External plugin adapters, activation/permission manifests and real tool integration tests remain pending.

## Validation

`python -m unittest discover -s tests -p "test_studio_plugins.py" -v`

Seven tests cover candidate uniqueness, disabled defaults, capability/department filtering, review-dependent exclusion, invalid inputs, diagnostic semantics and SQLite availability.
