import tempfile
import sqlite3
from unittest.mock import patch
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

    def test_connections_close_on_success_and_error(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / 'vault'; root.mkdir()
            note = root / 'alpha.md'
            note.write_text('armor', encoding='utf-8')
            db = Path(t) / 'index.sqlite'
            opened = []
            real_connect = sqlite3.connect

            def track(*args, **kwargs):
                conn = real_connect(*args, **kwargs)
                opened.append(conn)
                return conn

            with patch('tools.studio_context.sqlite3.connect', side_effect=track):
                build_index(root, db)
                search(db, 'armor')
                with self.assertRaises(ValueError):
                    search(db, '!!!')
                with patch('tools.studio_context.snippets', side_effect=ValueError('fixture')):
                    with self.assertRaises(ValueError):
                        build_index(root, db)
                self.assertEqual(len(search(db, 'armor')), 1)
            self.assertEqual(len(opened), 5)
            for conn in opened:
                with self.assertRaises(sqlite3.ProgrammingError):
                    conn.execute('SELECT 1')
            # Exercise file deletion while the connection objects still exist.
            db.unlink()
            self.assertFalse(db.exists())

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
