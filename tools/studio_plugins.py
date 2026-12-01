"""Advisory tool registry. Never installs, launches or grants access to tools."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
# id, name, policy, capabilities, departments, executable candidates, official URL
ROWS = (
    ('git', 'Git', 'local-open', 'version-control', 'engineering production qa knowledge', 'git', 'https://git-scm.com/'),
    ('sqlite', 'SQLite FTS5', 'local-open', 'local-data search', 'engineering knowledge player-experience qa', '', 'https://sqlite.org/fts5.html'),
    ('ripgrep', 'ripgrep', 'local-open', 'search', 'engineering knowledge qa', 'rg', 'https://github.com/BurntSushi/ripgrep'),
    ('godot', 'Godot', 'local-open', 'game-engine game-tests', 'engineering game-design qa', 'godot godot4 godot-mono', 'https://godotengine.org/license/'),
    ('blender', 'Blender', 'local-open', '3d-assets animation', 'art engineering', 'blender', 'https://www.blender.org/about/license/'),
    ('krita', 'Krita', 'local-open', '2d-art', 'art', 'krita', 'https://krita.org/en/about/license/'),
    ('inkscape', 'Inkscape', 'local-open', 'vector-art ui-assets', 'art', 'inkscape', 'https://inkscape.org/'),
    ('audacity', 'Audacity', 'local-open', 'audio-editing', 'audio', 'audacity', 'https://www.audacityteam.org/'),
    ('playwright', 'Playwright', 'local-open', 'browser-tests', 'engineering qa player-experience', 'playwright', 'https://playwright.dev/'),
    ('obsidian', 'Obsidian', 'terms-review', 'knowledge-ui', 'knowledge production narrative', 'obsidian', 'https://obsidian.md/pricing'),
    ('github', 'GitHub Free / CLI', 'hosted-review', 'remote-version-control issue-tracking', 'engineering production qa', 'gh', 'https://github.com/pricing'),
)


def catalog():
    return [{'id': i, 'name': n, 'policy': p, 'capabilities': c.split(),
             'departments': d.split(), 'executables': e.split(), 'official_url': u,
             'enabled': False, 'integration': 'manual-candidate'}
            for i, n, p, c, d, e, u in ROWS]


def detect(item):
    if item['id'] == 'sqlite':
        try:
            with sqlite3.connect(':memory:') as conn:
                conn.execute('CREATE VIRTUAL TABLE probe USING fts5(content)')
            status = 'fts5-available'
        except sqlite3.Error:
            status = 'fts5-unavailable'
    else:
        status = 'executable-found' if any(shutil.which(e) for e in item['executables']) else 'not-detected'
        if item['id'] == 'playwright' and status == 'not-detected':
            if importlib.util.find_spec('playwright') is not None:
                status = 'python-package-found'
    return {'status': status, 'integration_verified': False}


def select(role, capabilities, registry, include_review=False):
    if not isinstance(capabilities, (tuple, list)) or not capabilities or any(not isinstance(c, str) for c in capabilities):
        raise ValueError('Request explicit capabilities')
    roles = {r['id']: r['department'] for r in registry['roles']}
    if role not in roles:
        raise ValueError('Unknown role')
    department = roles[role]
    available = catalog()
    known = {c for item in available for c in item['capabilities']}
    requested = set(capabilities)
    if not requested <= known:
        raise ValueError('Unknown capability')
    candidates = []
    for item in available:
        matched = sorted(requested.intersection(item['capabilities']))
        if not matched or department not in item['departments']:
            continue
        if item['policy'] != 'local-open' and not include_review:
            continue
        candidates.append({**item, 'matched': matched, 'approval_required': True,
                           'diagnostic': detect(item)})
    covered = {c for item in candidates for c in item['matched']}
    return {'role': role, 'department': department, 'candidates': candidates,
            'unmatched': sorted(requested - covered), 'authorization': 'none'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('catalog')
    sub.add_parser('doctor')
    cmd = sub.add_parser('select')
    cmd.add_argument('--role', required=True)
    cmd.add_argument('--capability', action='append', required=True)
    cmd.add_argument('--include-review', action='store_true', help='Show terms/hosted candidates for review only')
    args = parser.parse_args()
    try:
        if args.command == 'catalog':
            result = catalog()
        elif args.command == 'doctor':
            result = [{**item, 'diagnostic': detect(item)} for item in catalog()]
        else:
            registry = json.loads((ROOT / 'core/agents/registry.json').read_text(encoding='utf-8'))
            result = select(args.role, args.capability, registry, args.include_review)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
