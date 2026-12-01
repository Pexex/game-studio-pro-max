import unittest
from tools.studio_composer import compose, markdown


class HybridTests(unittest.TestCase):
    def setUp(self):
        ids = ['crafting', 'shop', 'gathering', 'inventory', 'economy-sinks', 'movement', 'deck-zones']
        self.catalog = {'mechanics': [{'id': i, 'title': i, 'route': 'demo', 'skill': 'demo', 'path': i+'.md'} for i in ids],
                        'genres': [{'id': 'cozy-farming', 'mechanics': ['crafting', 'movement']},
                                   {'id': 'deckbuilder', 'mechanics': ['deck-zones', 'movement']}],
                        'styles': [{'id': i, 'title': i, 'principle': 'Design principle', 'gate': 'Review gate', 'path': i+'.md'} for i in ['cozy', 'hardcore', 'arcade']]}
        self.routes = {'demo': ('systems-designer', 'demo')}

    def run_compose(self, **kwargs):
        return compose(self.catalog, self.routes, **kwargs)

    def test_hybrid_union_and_provenance(self):
        r = self.run_compose(genre='cozy-farming', extra_genres=['deckbuilder', 'deckbuilder'], selected=['movement'], add_dependencies=True)
        self.assertEqual(r['genres'], ['cozy-farming', 'deckbuilder'])
        self.assertEqual(r['added_dependencies'], ['inventory'])
        rows = {t['id']: t for t in r['suggested_order']}
        self.assertEqual(rows['movement']['suggested_by'], ['explicit', 'cozy-farming', 'deckbuilder'])
        self.assertEqual(rows['inventory']['suggested_by'], ['reference-dependency'])
        self.assertEqual(r['authorization'], 'none')

    def test_exclusion_across_genres(self):
        r = self.run_compose(genre='cozy-farming', extra_genres=['deckbuilder'], exclude=['movement', 'inventory'], add_dependencies=True)
        self.assertNotIn('movement', r['selected'])
        self.assertFalse(r['dependency_complete'])
        self.assertTrue(r['missing_dependencies'][0]['excluded'])

    def test_styles_do_not_change_mechanics(self):
        a = self.run_compose(selected=['movement'])
        b = self.run_compose(selected=['movement'], styles=['hardcore', 'cozy', 'cozy'])
        self.assertEqual(a['suggested_order'], b['suggested_order'])
        self.assertEqual(len(b['styles']), 2)
        self.assertEqual(len(b['style_reviews']), 1)
        self.assertIn('Review gate', markdown(b))
        self.assertIn('low pressure', markdown(b))

    def test_invalid_style_or_secondary_genre(self):
        for kwargs in ({'styles': ['bad']}, {'extra_genres': ['bad']}):
            with self.assertRaises(ValueError):
                self.run_compose(selected=['movement'], **kwargs)

    def test_no_mechanics_from_style_alone(self):
        with self.assertRaises(ValueError):
            self.run_compose(styles=['cozy'])
