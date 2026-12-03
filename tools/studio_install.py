"""Generate project-scoped native agent definitions; never launch a model."""
import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PILOT = ('studio-director', 'chief-knowledge-officer', 'context-architect',
         'game-design-director', 'technical-director', 'gameplay-programmer',
         'qa-director', 'qa-engineer')
WRITERS = {'gameplay-programmer', 'technical-artist', 'animation-designer',
           'audio-implementer', 'build-and-release-engineer', 'software-architect'}
START = '''# Game Studio Pro Max — project entry point
Act as the Studio Director in the parent session. The human is Executive Producer.
Use only the minimum relevant specialist(s) and skills. Native agent names use gspm- prefixes.
Read the current project state and task-specific context; do not preload the entire library.
Use python -m tools.studio --help from the framework checkout for the unified local CLI.
Use the director planner and task/checkpoint/context CLI from the framework checkout.
Use studio_intelligence before delegation; resolve a model/effort pair within the current native host.
Use operator-approved native catalog and policy. Never infer model access, included usage or effort support.
If no adequate pair is confirmed or the catalog expired, refresh or ask; do not silently downgrade.
Prepare studio_dispatch for a started owner task or submitted review; inspect the native preview.
Pass an approved, bounded handoff to a specialist only after actual producer approval.
Use studio_runtime for supervised waves and studio_host_bridge for portable handoffs and operator-observed result receipts.
The bridge does not launch a client or authenticate telemetry; confirm actual settings, included usage and permissions separately.
Confirm effective model and effort in the active client; never report an unobserved selection as applied.
Do not fork the full parent history or spawn additional agents for a bounded handoff.
For material changes, obtain independent QA evidence; do not let the implementer self-approve.
Never purchase services, call paid APIs or bypass host approvals. Keep private vault notes outside public repositories.
Subagent instructions are not an access-control boundary. Configure host permissions separately.
If a role is not installed or native delegation is unavailable, use a manual handoff.
'''


def slug(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', value):
        raise ValueError('Invalid role or skill name')
    return value


def safe_path(root, relative):
    root = Path(root).resolve(strict=True)
    path = root.joinpath(*relative.split('/'))
    if not path.resolve().is_relative_to(root) or any(
        p.is_symlink() for p in [path, *path.parents] if root in p.parents
    ):
        raise ValueError('Unsafe path: ' + relative)
    return path


def detect():
    return {name: {'executable': shutil.which(name), 'native_support_verified': False}
            for name in ('codex', 'claude')} | {
                'antigravity': {'executable': shutil.which('agy') or shutil.which('antigravity'),
                                'native_support_verified': False}}


def definitions(host, profile='pilot', roles=(), skills=(), enable_write=False, root=ROOT, routes=None):
    if host not in ('codex', 'claude', 'antigravity', 'both', 'all') or profile not in ('pilot', 'all', 'custom'):
        raise ValueError('Unknown host or profile')
    if routes is None:
        from tools.studio_director import ROUTES
        routes = ROUTES
    registry = json.loads(safe_path(root, 'core/agents/registry.json').read_text(encoding='utf-8'))
    roster = {slug(r['id']): r for r in registry['roles']}
    selected = set(PILOT if profile == 'pilot' else roster if profile == 'all' else ())
    selected.update(slug(r) for r in roles)
    if not selected or not selected <= roster.keys():
        raise ValueError('Select existing roles; custom requires at least one role')
    chosen_skills = {slug(s) for s in skills}
    if profile == 'all':
        chosen_skills.update(slug(p.parent.name) for p in (Path(root) / '.agents/skills').glob('*/SKILL.md'))
    for name in selected:
        chosen_skills.update(slug(s) for s in roster[name]['skills'])
    for owner, *related in routes.values():
        if owner in selected:
            chosen_skills.update(slug(s) for s in related)
    quote = lambda value: json.dumps(value, ensure_ascii=False)
    output = {'STUDIO_START.md': START}
    for name in sorted(selected):
        role = roster[name]
        native = 'gspm-' + name
        description = role['scope']
        allowed = enable_write and name in WRITERS
        contract = safe_path(root, f'core/agents/{name}.md').read_text(encoding='utf-8')
        instructions = (contract + '\n\nStudio protocol: report to the parent Studio Director. '
                        'Read only the selected context and skills. Never approve your own work, '
                        'make paid calls, or bypass human approval. Return concise evidence and next steps. '
                        + ('Edit only the approved scope; do not deploy or merge.' if allowed else
                           'Advisory mode: do not edit files or run commands.'))
        if host in ('codex', 'both', 'all'):
            output[f'.codex/agents/{native}.toml'] = (f'name = {quote(native)}\n'
                f'description = {quote(description)}\ndeveloper_instructions = {quote(instructions)}\n')
        if host in ('claude', 'both', 'all'):
            tools = 'Read, Grep, Glob, Edit, Write, Bash' if allowed else 'Read, Grep, Glob'
            output[f'.claude/agents/{native}.md'] = (f'---\nname: {native}\n'
                f'description: {quote(description)}\ntools: {tools}\nmodel: inherit\n'
                'permissionMode: default\n---\n\n' + instructions + '\n')
        if host in ('antigravity', 'all'):
            tools = ['read_file', 'edit_file', 'write_file', 'run_command'] if allowed else ['read_file']
            output[f'.agents/agents/{native}.md'] = (f'---\nname: {native}\n'
                f'description: {quote(description)}\ntools: {quote(tools)}\n'
                'mainAgent: false\nsubagent: true\nmodel: inherit\n'
                f'commandExecutionPolicy: {"sandbox" if allowed else "off"}\n---\n\n' + instructions + '\n')
    for name in sorted(chosen_skills):
        content = safe_path(root, f'.agents/skills/{name}/SKILL.md').read_text(encoding='utf-8')
        if host in ('codex', 'antigravity', 'both', 'all'):
            output[f'.agents/skills/{name}/SKILL.md'] = content
        if host in ('claude', 'both', 'all'):
            output[f'.claude/skills/{name}/SKILL.md'] = content
    return output


def install(target, output, apply=False):
    root = Path(target).resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Target must be an existing project directory')
    report = []
    for relative, content in sorted(output.items()):
        path = safe_path(root, relative)
        status = 'new'
        if path.exists():
            status = 'unchanged' if path.is_file() and path.read_bytes() == content.encode('utf-8') else 'conflict'
        report.append({'path': relative, 'status': status})
    if apply:
        if any(row['status'] == 'conflict' for row in report):
            raise ValueError('Existing files differ; resolve conflicts without overwriting')
        for row in report:
            if row['status'] == 'new':
                path = safe_path(root, row['path'])
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open('xb') as stream:
                    stream.write(output[row['path']].encode('utf-8'))
                row['status'] = 'created'
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('detect')
    cmd = sub.add_parser('install')
    cmd.add_argument('--host', choices=['codex', 'claude', 'antigravity', 'both', 'all'], required=True)
    cmd.add_argument('--target', required=True)
    cmd.add_argument('--profile', choices=['pilot', 'all', 'custom'], default='pilot')
    cmd.add_argument('--role', action='append', default=[])
    cmd.add_argument('--skill', action='append', default=[])
    cmd.add_argument('--enable-write', action='store_true')
    cmd.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'detect':
            result = detect()
        else:
            output = definitions(args.host, args.profile, args.role, args.skill, args.enable_write)
            result = {'applied': args.apply, 'files': install(args.target, output, args.apply)}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
