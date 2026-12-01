import unittest
from tools.studio_atlas import search


class AtlasTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {
            'mechanics': [
                {'id': 'aim', 'title': 'Mira e ação', 'category': 'control', 'route': '3d', 'skill': 'game-feel', 'path': 'aim.md'},
                {'id': 'deck', 'title': 'Deck construction', 'category': 'cards', 'route': 'core-loop', 'skill': 'core-loop-design', 'path': 'deck.md'}],
            'genres': [{'id': 'cards', 'title': 'Card game', 'mechanics': ['deck'], 'path': 'cards.md'}],
            'styles': [{'id': 'cozy', 'title': 'Cozy', 'principle': 'Recovery', 'gate': 'Test recovery', 'path': 'cozy.md'}]}

    def test_all_metadata_and_pagination(self):
        first = search(self.catalog, limit=2)
        second = search(self.catalog, limit=2, offset=first['next_offset'])
        self.assertEqual(first['total'], 4)
        self.assertEqual(len(first['items'] + second['items']), 4)
        self.assertIsNone(second['next_offset'])
        self.assertEqual(first['authorization'], 'none')

    def test_accent_insensitive_and_all_terms(self):
        self.assertEqual(search(self.catalog, query='MIRA acao')['items'][0]['id'], 'aim')
        self.assertEqual(search(self.catalog, query='mira deck')['total'], 0)

    def test_genre_and_category_intersection(self):
        self.assertEqual(search(self.catalog, 'mechanics', category='cards', genre='cards')['items'][0]['id'], 'deck')
        self.assertEqual(search(self.catalog, 'mechanics', category='control', genre='cards')['total'], 0)

    def test_style_principle_search(self):
        self.assertEqual(search(self.catalog, 'styles', 'recovery')['items'][0]['id'], 'cozy')

    def test_invalid_filters(self):
        for kwargs in ({'kind': 'bad'}, {'category': 'cards'}, {'kind': 'mechanics', 'genre': 'bad'},
                       {'kind': 'mechanics', 'category': 'bad'}, {'limit': True}, {'offset': -1}, {'query': 'x'*257}):
            with self.assertRaises(ValueError):
                search(self.catalog, **kwargs)
