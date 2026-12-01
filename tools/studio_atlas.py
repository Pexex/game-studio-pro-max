"""Browse compact public design catalog metadata without loading pattern bodies."""
import argparse
import json
from pathlib import Path
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
KINDS = ('mechanics', 'genres', 'styles')


def normalize(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text.casefold())
                   if not unicodedata.combining(c))


def search(catalog, kind='all', query='', category=None, genre=None, limit=20, offset=0):
    if kind not in ('all', *KINDS):
        raise ValueError('Unknown catalog kind')
    if type(limit) is not int or not 1 <= limit <= 100 or type(offset) is not int or offset < 0:
        raise ValueError('Invalid pagination')
    if not isinstance(query, str) or len(query) > 256:
        raise ValueError('Invalid query')
    if (category is not None or genre is not None) and kind != 'mechanics':
        raise ValueError('Category and genre filters require kind mechanics')
    mechanics = catalog['mechanics']
    genres = {g['id']: g for g in catalog['genres']}
    if genre is not None and genre not in genres:
        raise ValueError('Unknown genre')
    if category is not None and category not in {m['category'] for m in mechanics}:
        raise ValueError('Unknown category')
    allowed = set(genres[genre]['mechanics']) if genre is not None else None
    terms = normalize(query).split()
    rows = []
    for group in KINDS if kind == 'all' else (kind,):
        for item in catalog.get(group, []):
            if category is not None and item['category'] != category:
                continue
            if allowed is not None and item['id'] not in allowed:
                continue
            fields = ('id', 'title', 'category', 'route', 'skill', 'principle', 'gate')
            haystack = normalize(' '.join(item.get(k, '') for k in fields))
            if not all(word in haystack for word in terms):
                continue
            row = {'kind': group, 'id': item['id'], 'title': item['title'], 'path': item['path']}
            if group == 'mechanics':
                row.update({k: item[k] for k in ('category', 'route', 'skill')})
            elif group == 'genres':
                row['mechanic_count'] = len(item['mechanics'])
            else:
                row['principle'] = item['principle']
            rows.append(row)
    rows.sort(key=lambda row: (row['kind'], row['id']))
    return {'items': rows[offset:offset+limit], 'total': len(rows),
            'next_offset': offset + limit if offset + limit < len(rows) else None,
            'authorization': 'none'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kind', choices=('all', *KINDS), default='all')
    p.add_argument('--query', default='')
    p.add_argument('--category')
    p.add_argument('--genre')
    p.add_argument('--limit', type=int, default=20)
    p.add_argument('--offset', type=int, default=0)
    a = p.parse_args()
    try:
        catalog = json.loads((ROOT / 'core/library/catalog.json').read_text(encoding='utf-8'))
        result = search(catalog, a.kind, a.query, a.category, a.genre, a.limit, a.offset)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        p.exit(2, f'Error: {exc}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
