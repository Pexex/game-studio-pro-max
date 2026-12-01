import tempfile
import unittest
from pathlib import Path
from tools.studio_context import build_index, markdown_files, search, pack, safe_query

class ContextTests(unittest.TestCase):
    def test_build_search_pack(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / 'vault'; root.mkdir()
            (root / 'alpha.md').write_text('Armadura defesa e combate.\n', encoding='utf-8')
            db = Path(t) / 'index.sqlite'
            self.assertEqual(build_index(root, db), 1)
            found = search(db, 'armadura', 2)
            self.assertEqual(found[0]['path'], 'alpha.md')
            self.assertIn('Armadura', pack(found, 200))

    def test_exclusions(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t); (root / '.obsidian').mkdir()
            (root / '.obsidian' / 'private.md').write_text('secret')
            (root / 'ok.md').write_text('public')
            self.assertEqual([x.name for x in markdown_files(root)], ['ok.md'])

    def test_query_is_literal(self):
        self.assertEqual(safe_query('armor OR DROP'), '"armor" OR "OR" OR "DROP"')
        with self.assertRaises(ValueError): safe_query('!!!')

    def test_small_pack_rejected(self):
        with self.assertRaises(ValueError): pack([], 99)

if __name__ == '__main__':
    unittest.main()
