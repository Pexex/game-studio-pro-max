import unittest
from unittest.mock import patch
from tools.studio_composer import compose, markdown


class ComposerTests(unittest.TestCase):
    def setUp(self):
        ids = ['crafting', 'shop', 'gathering', 'inventory', 'economy-sinks',
               'day-night', 'quest-state', 'save-checkpoint', 'loot-table']
        self.catalog = {'mechanics': [{'id': i, 'title': i, 'route': 'economy',
                                      'skill': 'economy-simulation', 'path': i + '.md'} for i in ids],
                        'genres': [{'id': 'cozy', 'mechanics': ['crafting', 'day-night']}]}
        self.routes = {'economy': ('economy-designer', 'balance-math')}

    def run_compose(self, **kwargs):
        return compose(self.catalog, self.routes, **kwargs)

    def test_missing_dependency_not_silently_added(self):
        r = self.run_compose(selected=['crafting'])
        self.assertFalse(r['dependency_complete'])
        self.assertEqual(r['added_dependencies'], [])
        self.assertEqual(r['missing_dependencies'][0]['requires'], 'inventory')

    def test_closure_and_order(self):
        r = self.run_compose(selected=['shop'], add_dependencies=True)
        self.assertTrue(r['dependency_complete'])
        self.assertEqual(r['added_dependencies'], ['economy-sinks', 'inventory'])
        self.assertEqual([t['id'] for t in r['suggested_order']][-1], 'shop')

    def test_explicit_exclusion_preserved(self):
        r = self.run_compose(genre='cozy', exclude=['inventory'], add_dependencies=True)
        self.assertFalse(r['dependency_complete'])
        self.assertTrue(r['missing_dependencies'][0]['excluded'])

    def test_genre_merge_and_tensions(self):
        r = self.run_compose(genre='cozy', selected=['quest-state', 'save-checkpoint'], add_dependencies=True)
        self.assertEqual(len(r['review_warnings']), 3)
        self.assertEqual(r['authorization'], 'none')
        self.assertEqual(r['status'], 'proposal')
        self.assertIn('qa-engineer', r['roles'])

    def test_invalid_selection(self):
        for kwargs in ({}, {'genre': 'bad'}, {'selected': ['bad']},
                       {'selected': ['shop'], 'exclude': ['shop']}):
            with self.assertRaises(ValueError): self.run_compose(**kwargs)

    def test_cycle_rejected(self):
        with patch('tools.studio_composer.DEPENDENCIES', {'shop': ('inventory',), 'inventory': ('shop',)}):
            with self.assertRaises(ValueError): self.run_compose(selected=['shop'])

    def test_deterministic_and_markdown(self):
        a = self.run_compose(selected=['crafting', 'shop'], add_dependencies=True)
        b = self.run_compose(selected=['shop', 'crafting'], add_dependencies=True)
        self.assertEqual(a, b)
        self.assertIn('Not approved', markdown(a))
        self.assertIn('TBD', markdown(a))

    def test_transitive_dependencies(self):
        with patch('tools.studio_composer.DEPENDENCIES', {'shop': ('crafting',), 'crafting': ('inventory',)}):
            r = self.run_compose(selected=['shop'], add_dependencies=True)
            self.assertEqual([t['id'] for t in r['suggested_order']], ['inventory', 'crafting', 'shop'])
