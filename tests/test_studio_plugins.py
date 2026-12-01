import unittest
from unittest.mock import patch
from tools.studio_plugins import catalog, detect, select


class PluginTests(unittest.TestCase):
    registry = {'roles': [{'id': 'gameplay-programmer', 'department': 'engineering'},
                          {'id': 'concept-artist', 'department': 'art'},
                          {'id': 'chief-knowledge-officer', 'department': 'knowledge'}]}

    def test_catalog_unique_and_disabled(self):
        rows = catalog()
        self.assertEqual(len(rows), 11)
        self.assertEqual(len({r['id'] for r in rows}), len(rows))
        self.assertTrue(all(not r['enabled'] for r in rows))

    @patch('tools.studio_plugins.shutil.which', return_value=None)
    def test_select_by_capability_and_department(self, which):
        result = select('concept-artist', ['3d-assets', 'game-engine'], self.registry)
        self.assertEqual([r['id'] for r in result['candidates']], ['blender'])
        self.assertEqual(result['unmatched'], ['game-engine'])
        self.assertEqual(result['authorization'], 'none')
        self.assertTrue(result['candidates'][0]['approval_required'])

    def test_hosted_and_terms_excluded_by_default(self):
        self.assertEqual(select('gameplay-programmer', ['issue-tracking'], self.registry)['candidates'], [])
        self.assertEqual(select('chief-knowledge-officer', ['knowledge-ui'], self.registry)['candidates'], [])
        result = select('gameplay-programmer', ['issue-tracking'], self.registry, True)
        self.assertEqual(result['candidates'][0]['policy'], 'hosted-review')
        self.assertFalse(result['candidates'][0]['enabled'])

    def test_invalid_role_or_capability(self):
        for role, caps in [('unknown', ['search']), ('concept-artist', ['unknown']), ('concept-artist', [])]:
            with self.assertRaises(ValueError): select(role, caps, self.registry)

    @patch('tools.studio_plugins.shutil.which', return_value='/usr/bin/blender')
    def test_detection_not_integration(self, which):
        item = next(r for r in catalog() if r['id'] == 'blender')
        self.assertEqual(detect(item), {'status': 'executable-found', 'integration_verified': False})

    def test_sqlite_probe(self):
        item = next(r for r in catalog() if r['id'] == 'sqlite')
        self.assertIn(detect(item)['status'], ('fts5-available', 'fts5-unavailable'))

    @patch('tools.studio_plugins.importlib.util.find_spec', return_value=object())
    @patch('tools.studio_plugins.shutil.which', return_value=None)
    def test_playwright_package_only(self, which, spec):
        item = next(r for r in catalog() if r['id'] == 'playwright')
        self.assertEqual(detect(item)['status'], 'python-package-found')
        self.assertFalse(detect(item)['integration_verified'])
