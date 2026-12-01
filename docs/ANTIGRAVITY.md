# Antigravity native adapter

The framework generates workspace-local custom subagent definitions; Antigravity supplies all inference and agent execution. No SDK, API key, model API or local inference server is used. Client quotas and available features are determined by Google and the user's account.

## Install

From the framework checkout, point to an existing game directory. Preview first.

```bash
python -m tools.studio_install install --host antigravity --target ../my-game
python -m tools.studio_install install --host antigravity --target ../my-game --apply
```

Use `--host all` for all three clients or `--profile all` for every role and skill. The existing `--host both` alias continues to mean Codex plus Claude Code. Codex and Antigravity share the same installed skill files.

## Native definitions

- `.agents/agents/gspm-<role>.md`: Markdown with YAML frontmatter.
- `.agents/skills/<skill>/SKILL.md`: skills loaded on demand.
- `STUDIO_START.md`: read explicitly in the parent session. No global rules or settings are overwritten.

Open the target project in Antigravity and ask its parent agent to read STUDIO_START.md and act as Studio Director. The generated custom agents are subagents, not primary agents. The parent selects and invokes only installed roles with bounded handoffs, or uses a manual handoff if the native feature is unavailable.

Subagents inherit the client's model selection. Advisory roles receive read_file and command execution off. With explicit --enable-write, selected implementation roles receive read_file, edit_file, write_file and run_command with sandbox policy. The client's inherited permissions and human approval remain authoritative. This is not a guarantee of filesystem isolation. Do not enable paid orchestration modes or bypass approvals. The installer does not preload skills or configure network tools, MCP or global permissions.

## Verification

Eleven installer fixture tests passed locally (seven existing and four added). No live Antigravity session, actual model calls or native permission behavior has been tested. The user should verify discovery and tool permissions in the installed client before real use.

Official documentation consulted December 1, 2026:
- https://antigravity.google/docs/subagents
- https://antigravity.google/docs/skills
- https://antigravity.google/docs/rules/
