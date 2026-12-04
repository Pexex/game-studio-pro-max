import tempfile
import unittest
from pathlib import Path
from tests.platform_helpers import symlink_or_skip
from tools.studio_pack import catalog, delta, make_pack


class PackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'studio'
        self.vault = Path(tmp.name) / 'vault'
        self.skill = '.agents/skills/game-feel/SKILL.md'
        self.put(self.root, 'AGENTS.md', 'Policy: approval required')
        self.put(self.root, self.skill, '---\nname: game-feel\ndescription: Responsiveness\n---\nSkill body')
        self.put(self.vault, 'state.md', 'Current project state')
        role = 'core/agents/gameplay-programmer.md'
        self.put(self.root, role, 'Implement the task')
        self.plan = {'context_paths': [role, self.skill], 'task': 'Prototype', 'acceptance': 'Evidence',
                     'owner': 'gameplay-programmer', 'cost_policy': 'free-only', 'approval_required': True}

    def put(self, root, name, content):
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding='utf-8')

    def pack(self, notes=(), budget=1000):
        return make_pack(self.plan, self.vault, ['state.md'], notes, budget, self.root)

    def test_catalog(self):
        self.assertEqual(catalog(self.root), [{'name': 'game-feel', 'path': self.skill, 'description': 'Responsiveness'}])

    def test_required_sources(self):
        result = self.pack()
        self.assertIn('Policy: approval required', result['context'])
        self.assertIn('Current project state', result['context'])
        self.assertIn('Prototype', result['context'])
        self.assertEqual(result['context_chars'], len(result['context']))
        self.assertEqual(result['authorization'], 'none')

    def test_dedup_optional_and_budget(self):
        self.put(self.vault, 'duplicate.md', 'Current project state')
        self.put(self.vault, 'big.md', 'x' * 2000)
        self.put(self.vault, 'small.md', 'Useful note')
        result = self.pack(['duplicate.md', 'big.md', 'small.md'])
        self.assertEqual([m['status'] for m in result['manifest'][-3:]], ['duplicate', 'over_budget', 'included'])
        self.assertLessEqual(result['context_chars'], 1000)
        self.assertIn('Useful note', result['context'])

    def test_required_overflow_fails(self):
        self.put(self.vault, 'state.md', 'x' * 2000)
        with self.assertRaises(ValueError): self.pack()

    def test_path_traversal_and_invalid_plan(self):
        with self.assertRaises(ValueError): self.pack(['../studio/AGENTS.md'])
        self.plan['context_paths'] = ['AGENTS.md']
        with self.assertRaises(ValueError): self.pack()

    def test_delta(self):
        self.put(self.vault, 'old.md', 'Old')
        before = self.pack(['old.md'])
        self.put(self.vault, 'state.md', 'Changed')
        self.put(self.vault, 'new.md', 'New')
        changes = delta(before, self.pack(['new.md']))
        self.assertEqual(changes['changed'], ['vault:state.md'])
        self.assertEqual(changes['added'], ['vault:new.md'])
        self.assertEqual(changes['removed'], ['vault:old.md'])
        self.assertIn('studio:AGENTS.md', changes['unchanged'])

    def test_reject_no_state_or_paid(self):
        with self.assertRaises(ValueError): make_pack(self.plan, self.vault, [], [], root=self.root)
        self.plan['cost_policy'] = 'paid'
        with self.assertRaises(ValueError): self.pack()

    def test_symlink(self):
        symlink_or_skip(self, self.vault / 'alias.md', self.root / 'AGENTS.md')
        with self.assertRaises(ValueError): self.pack(['alias.md'])
