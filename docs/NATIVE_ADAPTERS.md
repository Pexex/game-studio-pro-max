# Native adapters — configuration installer

The project-local installer produces custom agent definitions from the registry and copies only selected Markdown skills. It does not install the AI clients, invoke models, grant permission, or activate a paid plan. Existing client subscriptions and inference limits are separate from the free framework.

## Detect executables

From the framework checkout:

```bash
python -m tools.studio_install detect
```

Detection checks PATH for codex, claude and Antigravity (agy or antigravity). An executable being present does not establish support for subagents or credentials. No executable is launched.

## Install in an existing game project

Preview first. Replace ../my-game with an existing project directory.

```bash
python -m tools.studio_install install --host all --target ../my-game
python -m tools.studio_install install --host all --target ../my-game --apply
```

Choose host codex, claude, antigravity, both (Codex + Claude), or all (all three). Default pilot profile installs eight role definitions per chosen host: director, knowledge officer, context architect, design director, technical director, gameplay programmer, QA director and QA engineer. The associated registry and route skills are copied, not preloaded. For all 41 roles and 40 skills use --profile all. For a minimal custom team:

```bash
python -m tools.studio_install install --host codex --target ../my-game --profile custom --role gameplay-programmer --role qa-engineer --skill balance-math --apply
```

Review the output; if a file differs, the installer refuses before writing. Identical files are skipped. No AGENTS.md, CLAUDE.md, config.toml, settings.json or global home configuration is modified. Writes use exclusive file creation; an unexpected filesystem failure can leave a partial installation. Inspect and rerun. There is no automatic upgrade or removal command. Adding new roles is supported; changing existing generated role settings needs manual review and replacement.

The current skill catalog consists of single SKILL.md files. Future skills with supporting resources will require a resource-aware installer.

## Use the parent session as Studio Director

Open the target project in your preferred client and explicitly ask: "Read STUDIO_START.md and act as Studio Director. Use only the approved task, the selected specialist and QA where needed." Alternatively, manually reference STUDIO_START.md in your existing project instructions. Start a fresh session if the host needs to rediscover agents.

Native names use gspm- prefixes, e.g. gspm-gameplay-programmer. The planner still uses canonical registry IDs; prefix them when invoking a native agent. Choose a registered owner and reviewer, ensure both are installed, and hand over only the approved context pack. Run the Python director, task, checkpoint and context tools from the framework checkout; the installer does not copy the CLI into the game project. If custom delegation is not supported, use a serialized handoff in the parent session. Neither nesting nor parallel execution is required.

## Host formats and permissions

| Host | Agents | Skills |
|---|---|---|
| Codex | .codex/agents/gspm-*.toml | .agents/skills/ |
| Claude Code | .claude/agents/gspm-*.md | .claude/skills/ |
| Antigravity | .agents/agents/gspm-*.md | .agents/skills/ |

Codex agents use name, description and developer_instructions. They inherit the session's sandbox and approval policy; instructions asking for read-only behavior do NOT create an isolated sandbox. Configure the parent host with appropriate approvals and least privilege. Claude agents default to Read, Grep and Glob and manually read selected skill files (no automatic skills preload). --enable-write explicitly adds Edit, Write and Bash to the implementation role allowlist and changes Codex role guidance; it does not alter parent settings. Bash is broad capability, not a filesystem boundary. Review agents remain read-only and can review supplied test evidence; independently rerun tests using a separately authorized environment. Do not use bypass permission modes.

No MCP servers are automatically enabled by the installer; no paid providers, model overrides or background workers are enabled. To configure the optional local read-only server manually, see [STUDIO_MCP.md](STUDIO_MCP.md). The framework delegates intelligence to the native host. No direct model inference API, local model server or model API key is required or provided. Always inspect current host support before delegating; this is configuration generation, not proof of real subagent execution.

## Official references (checked 2026-12-01)

- https://learn.chatgpt.com/docs/agent-configuration/subagents — project-scoped custom agents and inherited permissions.
- https://code.claude.com/docs/en/sub-agents — Markdown frontmatter, tools, permission modes and skill loading.
- https://developers.openai.com/api/reference/cli — project skill directories for Codex and Claude Code.

## Verification

`python -m unittest discover -s tests -v`

Seven fixture-based tests exercise native file generation, TOML parsing on Python 3.11+, selected skills, advisory defaults, opt-in writing, QA separation, idempotence, conflicts, invalid role names, symlinks and conservative detection. Native client execution and complete repository integration are separate validation steps.

For Antigravity-specific permissions and startup, see [ANTIGRAVITY.md](ANTIGRAVITY.md). The Antigravity generator adds four fixture tests; native execution has not been verified.

For new installations use [Studio Setup](STUDIO_SETUP.md), which wraps the existing definition generator with a managed-file manifest, private project state initialization and read-only diagnostics. The low-level studio_install command remains unchanged and does not adopt or update existing files.
