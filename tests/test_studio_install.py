import json
import tempfile
import unittest
from pathlib import Path
from tools.studio_install import definitions, install, detect


class InstallerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'source'
        self.target = Path(tmp.name) / 'game'
        self.target.mkdir()
        self.role = 'gameplay-programmer'
        self.put('core/agents/registry.json', json.dumps({'roles': [
            {'id': self.role, 'scope': 'Implement gameplay', 'skills': ['game-feel']},
            {'id': 'qa-engineer', 'scope': 'Review evidence', 'skills': ['playtesting']}
        ]}))
        for role in (self.role, 'qa-engineer'):
            self.put(f'core/agents/{role}.md', 'Role contract')
        for skill in ('game-feel', 'playtesting', '3d-gameplay'):
            self.put(f'.agents/skills/{skill}/SKILL.md', f'---\nname: {skill}\n---\nSkill')

    def put(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')

    def generate(self, host='both', roles=None, write=False):
        return definitions(host, 'custom', roles or [self.role], enable_write=write,
                           root=self.root, routes={'3d': (self.role, '3d-gameplay')})

    def test_native_formats_and_selective_skills(self):
        out = self.generate()
        self.assertIn('.agents/skills/3d-gameplay/SKILL.md', out)
        self.assertIn('.claude/skills/game-feel/SKILL.md', out)
        self.assertNotIn('.claude/skills/playtesting/SKILL.md', out)
        toml = out['.codex/agents/gspm-gameplay-programmer.toml']
        try:
            import tomllib
        except ImportError:
            self.assertIn('developer_instructions = ', toml)
        else:
            self.assertEqual(tomllib.loads(toml)['name'], 'gspm-gameplay-programmer')
        self.assertIn('tools: Read, Grep, Glob\n', out['.claude/agents/gspm-gameplay-programmer.md'])
        self.assertNotIn('skills:', out['.claude/agents/gspm-gameplay-programmer.md'])

    def test_dry_run_and_idempotent_install(self):
        out = self.generate()
        self.assertTrue(all(r['status'] == 'new' for r in install(self.target, out)))
        self.assertEqual(list(self.target.iterdir()), [])
        self.assertTrue(all(r['status'] == 'created' for r in install(self.target, out, True)))
        self.assertTrue(all(r['status'] == 'unchanged' for r in install(self.target, out, True)))

    def test_conflict_preflight(self):
        (self.target / 'STUDIO_START.md').write_text('User instructions')
        with self.assertRaises(ValueError): install(self.target, self.generate(), True)
        self.assertEqual(list(self.target.iterdir()), [self.target / 'STUDIO_START.md'])

    def test_write_scope_and_reviewer(self):
        out = self.generate(roles=[self.role, 'qa-engineer'], write=True)
        self.assertIn('Edit, Write, Bash', out['.claude/agents/gspm-gameplay-programmer.md'])
        self.assertIn('tools: Read, Grep, Glob\n', out['.claude/agents/gspm-qa-engineer.md'])
        self.assertNotIn('sandbox_mode', out['.codex/agents/gspm-qa-engineer.toml'])

    def test_unknown_role_and_path(self):
        for role in ('../outside', 'unknown'):
            with self.assertRaises(ValueError): self.generate(roles=[role])

    def test_symlink_target(self):
        try:
            (self.target / '.codex').symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest('Symlinks unavailable')
        with self.assertRaises(ValueError): install(self.target, self.generate())

    def test_detect_does_not_claim_native_support(self):
        self.assertTrue(all(not item['native_support_verified'] for item in detect().values()))
