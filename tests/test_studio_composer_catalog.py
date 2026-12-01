import unittest
from tools.studio_composer import compose


class CatalogRuleTests(unittest.TestCase):
    def setUp(self):
        ids = ('crafting', 'shop', 'gathering', 'inventory', 'economy-sinks',
               'deck-zones', 'card-costs', 'effect-resolution', 'turn-order', 'action-points')
        self.catalog = {
            'mechanics': [{'id': i, 'title': i, 'route': 'demo', 'skill': 'demo',
                           'path': i + '.md'} for i in ids],
            'genres': [{'id': 'cards', 'mechanics': ['card-costs', 'effect-resolution']}],
            'composition_rules': {
                'dependencies': {'card-costs': ['deck-zones'], 'action-points': ['turn-order']},
                'tensions': [['card-costs', 'effect-resolution', 'Define payment and ordering.']]}}
        self.routes = {'demo': ('systems-designer', 'demo')}

    def test_catalog_dependencies_and_tensions(self):
        result = compose(self.catalog, self.routes, genre='cards', add_dependencies=True)
        self.assertTrue(result['dependency_complete'])
        self.assertEqual(result['added_dependencies'], ['deck-zones'])
        self.assertEqual(len(result['review_warnings']), 1)
        order = [t['id'] for t in result['suggested_order']]
        self.assertLess(order.index('deck-zones'), order.index('card-costs'))

    def test_excluded_catalog_dependency(self):
        result = compose(self.catalog, self.routes, genre='cards', exclude=['deck-zones'], add_dependencies=True)
        self.assertFalse(result['dependency_complete'])
        self.assertTrue(result['missing_dependencies'][0]['excluded'])

    def test_duplicate_builtin_dependency_refused(self):
        self.catalog['composition_rules']['dependencies']['shop'] = ['inventory']
        with self.assertRaises(ValueError):
            compose(self.catalog, self.routes, genre='cards')

    def test_invalid_catalog_dependency_refused(self):
        self.catalog['composition_rules']['dependencies']['card-costs'] = ['unknown']
        with self.assertRaises(ValueError):
            compose(self.catalog, self.routes, genre='cards')

    def test_cycle_across_rule_sources(self):
        self.catalog['composition_rules']['dependencies']['inventory'] = ['crafting']
        with self.assertRaises(ValueError):
            compose(self.catalog, self.routes, genre='cards')
