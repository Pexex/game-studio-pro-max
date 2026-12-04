#!/usr/bin/env python3
"""Offline context retrieval for Markdown vaults. No external dependencies."""
import argparse
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path

IGNORE = {'.git', '.obsidian', '.cache', '.venv', '__pycache__', 'node_modules'}

def markdown_files(root):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError(f'Not a directory: {root}')
    return sorted(p for p in root.rglob('*.md') if not any(part in IGNORE or part.casefold() == 'shared memory' for part in p.relative_to(root).parts) and p.is_file())

def snippets(path, max_chars=2400):
    text = path.read_text(encoding='utf-8')
    return [text[i:i+max_chars] for i in range(0, len(text), max_chars)] or ['']

def init_db(conn):
    conn.execute('CREATE VIRTUAL TABLE IF NOT EXISTS documents USING fts5(path UNINDEXED, part UNINDEXED, content)')

def build_index(root, db_path):
    root = Path(root).resolve()
    db = Path(db_path)
    db.parent.mkdir(parents=True, exist_ok=True)
    # A sqlite3.Connection context commits/rolls back but does not close.
    # Close explicitly, including on errors, so Windows can release the file.
    with closing(sqlite3.connect(db)) as conn, conn:
        init_db(conn)
        conn.execute('DELETE FROM documents')
        count = 0
        for path in markdown_files(root):
            for i, chunk in enumerate(snippets(path)):
                conn.execute('INSERT INTO documents(path,part,content) VALUES (?,?,?)', (str(path.relative_to(root)), str(i), chunk))
                count += 1
    return count

def safe_query(query):
    words = re.findall(r'[^\W_]+', query, flags=re.UNICODE)
    if not words:
        raise ValueError('Search requires words')
    return ' OR '.join('"' + word.replace('"', '') + '"' for word in words[:12])

def search(db_path, query, limit=5):
    if not 1 <= limit <= 100:
        raise ValueError('Limit must be 1..100')
    with closing(sqlite3.connect(db_path)) as conn:
        return [{'path': path, 'part': int(part), 'excerpt': content[:1000], 'score': round(score, 5)}
                for path, part, content, score in conn.execute('SELECT path,part,content,bm25(documents) FROM documents WHERE documents MATCH ? ORDER BY bm25(documents) LIMIT ?', (safe_query(query), limit))]

def pack(results, char_budget=5000):
    if char_budget < 100:
        raise ValueError('Context budget must be >=100 characters')
    out = []
    remaining = char_budget
    for result in results:
        prefix = f"### {result['path']} [chunk {result['part']}]\n"
        available = remaining - len(prefix) - 1
        if available <= 0:
            break
        block = prefix + result['excerpt'][:available] + '\n'
        out.append(block)
        remaining -= len(block)
        if remaining <= 0:
            break
    return ''.join(out)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('index'); b.add_argument('vault'); b.add_argument('--db', default='.cache/studio-index.sqlite')
    s = sub.add_parser('search'); s.add_argument('query'); s.add_argument('--db', default='.cache/studio-index.sqlite'); s.add_argument('--limit', type=int, default=5)
    c = sub.add_parser('pack'); c.add_argument('query'); c.add_argument('--db', default='.cache/studio-index.sqlite'); c.add_argument('--limit', type=int, default=5); c.add_argument('--char-budget', type=int, default=5000)
    args = p.parse_args()
    if args.cmd == 'index': print(json.dumps({'chunks': build_index(args.vault, args.db)}, ensure_ascii=False))
    elif args.cmd == 'search': print(json.dumps(search(args.db, args.query, args.limit), ensure_ascii=False, indent=2))
    else: print(pack(search(args.db, args.query, args.limit), args.char_budget))

if __name__ == '__main__':
    main()
