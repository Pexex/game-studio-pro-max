"""Compose proposed mechanic sets locally; never approve or implement them."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Required within these reference patterns, not universal game-design laws.
DEPENDENCIES = {
    'crafting': ('inventory',),
    'shop': ('inventory', 'economy-sinks'),
    'gathering': ('inventory',),
}
# Conditional design tensions, not proven incompatibilities.
TENSIONS = (
    ('day-night', 'quest-state', 'Define deadline, rollover and missed-event recovery.'),
    ('day-night', 'save-checkpoint', 'Define pause, offline time and clock restoration.'),
    ('loot-table', 'save-checkpoint', 'Persist RNG/pity and reward IDs; define reload policy.'),
    ('crafting', 'save-checkpoint', 'Persist or roll back pending resource transactions.'),
    ('status-effects', 'cooldown', 'Define timer source, modifier order and pause behavior.'),
    ('aim-and-charge', 'stamina', 'Define debit timing, cancellation and insufficient-resource behavior.'),
    ('objective-score', 'save-checkpoint', 'Define round restoration and scoring-event deduplication.'),
    ('procedural-layout', 'quest-state', 'Validate required quest targets across generated seeds.'),
    ('relationship', 'dialogue-choice', 'Define consequence ordering and repeated-choice policy.'),
    ('health-damage', 'encounter-waves', 'Define defeat, despawn and simultaneous completion ordering.'),
)


STYLE_TENSIONS = (
    ('cozy', 'hardcore', 'Decide which situations have low pressure and which demand mastery; specify recovery.'),
    ('arcade', 'simulation', 'Choose which real-world constraints to preserve and which to simplify for responsiveness.'),
    ('minimalist', 'sandbox', 'Bound the tool set and distinguish emergent depth from interface complexity.'),
    ('competitive', 'procedural', 'Define fair generation, information symmetry and reproducible seeds.'),
    ('story-driven', 'procedural', 'Preserve narrative continuity and required story beats across generated content.'),
)


def compose(catalog, routes, selected=(), genre=None, exclude=(), add_dependencies=False,
            *, extra_genres=(), styles=()):
    mechanics = {m['id']: m for m in catalog['mechanics']}
    genres = {g['id']: g for g in catalog['genres']}
    if len(mechanics) != len(catalog['mechanics']) or len(genres) != len(catalog['genres']):
        raise ValueError('Duplicate catalog ID')
    style_rows = {s['id']: s for s in catalog.get('styles', [])}
    if len(style_rows) != len(catalog.get('styles', [])):
        raise ValueError('Duplicate style ID')
    chosen_genres = sorted(set(extra_genres) | ({genre} if genre is not None else set()))
    chosen_styles = sorted(set(styles))
    if any(g not in genres for g in chosen_genres):
        raise ValueError('Unknown genre')
    if any(s not in style_rows for s in chosen_styles):
        raise ValueError('Unknown style')
    if any(i not in mechanics for i in (*selected, *exclude)):
        raise ValueError('Unknown mechanic')
    if set(selected) & set(exclude):
        raise ValueError('Explicit selection and exclusion overlap')
    sources = {item: ['explicit'] for item in selected}
    for g in chosen_genres:
        for item in genres[g]['mechanics']:
            sources.setdefault(item, []).append(g)
    requested = set(sources)
    requested -= set(exclude)
    if not requested or not requested <= mechanics.keys():
        raise ValueError('Select at least one known mechanic')
    rules = catalog.get('composition_rules', {})
    dependencies = dict(DEPENDENCIES)
    for item, required in rules.get('dependencies', {}).items():
        if item in dependencies or not isinstance(required, list) or len(set(required)) != len(required):
            raise ValueError('Invalid or duplicate dependency rule')
        dependencies[item] = tuple(required)
    tensions = (*TENSIONS, *rules.get('tensions', []))
    style_reviews = [{'styles': [a, b], 'review': note}
                     for a, b, note in STYLE_TENSIONS if {a, b} <= set(chosen_styles)]
    active = set(requested)
    excluded = set(exclude)
    # Validate the whole reference graph before computing closure.
    for item, deps in dependencies.items():
        if item not in mechanics or any(d not in mechanics for d in deps):
            raise ValueError('Dependency rule references unknown mechanic')
    visiting, visited, order = set(), set(), []

    def visit(item):
        if item in visiting:
            raise ValueError('Cyclic dependency rule')
        if item in visited:
            return
        visiting.add(item)
        for dep in sorted(dependencies.get(item, ())):
            visit(dep)
        visiting.remove(item)
        visited.add(item)
        order.append(item)

    for item in sorted(mechanics):
        visit(item)
    if add_dependencies:
        for item in reversed(order):
            if item in active:
                active.update(d for d in dependencies.get(item, ()) if d not in excluded)
    missing = [{'mechanic': item, 'requires': dep, 'excluded': dep in excluded}
               for item in sorted(active) for dep in dependencies.get(item, ()) if dep not in active]
    warnings = [{'mechanics': [a, b], 'review': note} for a, b, note in tensions if {a, b} <= active]
    tasks, skills, roles = [], set(), {'studio-director', 'qa-engineer'}
    for item in order:
        if item not in active:
            continue
        m = mechanics[item]
        owner, *route_skills = routes[m['route']]
        tasks.append({'id': item, 'title': m['title'], 'route': m['route'], 'owner': owner,
                      'pattern': m['path'], 'requires': list(dependencies.get(item, ())),
                      'suggested_by': sources.get(item, ['reference-dependency'])})
        roles.add(owner)
        skills.update([m['skill'], *route_skills])
    return {'schema_version': 1, 'status': 'proposal', 'authorization': 'none',
            'genre': genre, 'genres': chosen_genres,
            'styles': [style_rows[s] for s in chosen_styles], 'style_reviews': style_reviews,
            'selected': sorted(requested), 'added_dependencies': sorted(active - requested),
            'excluded': sorted(excluded), 'missing_dependencies': missing, 'review_warnings': warnings,
            'dependency_complete': not missing, 'suggested_order': tasks,
            'roles': sorted(roles), 'skills': sorted(skills),
            'limitations': 'Reference dependencies and pairwise review prompts only; no proof of compatibility, balance, approval or implementation.'}


def markdown(result):
    lines = ['# Gameplay composition — proposal', '', 'Not approved. Review all design choices and actual engine constraints.', '',
             '## Mechanic implementation order (dependency order, not a schedule)']
    for t in result['suggested_order']:
        lines += [f"- **{t['title']}** (`{t['id']}`) — {t['owner']} / `{t['route']}`",
                  f"  - Reference: `{t['pattern']}`",
                  '  - Parameters, interactions and acceptance evidence: TBD.']
    lines += ['', '## Missing reference dependencies']
    lines += [f"- {m['mechanic']} requires {m['requires']} (excluded: {m['excluded']})" for m in result['missing_dependencies']] or ['- None detected by current rules.']
    lines += ['', '## Design decisions to review']
    lines += ['- ' + ' + '.join(w['mechanics']) + ': ' + w['review'] for w in result['review_warnings']] or ['- No pairwise warning detected; compatibility still unverified.']
    lines += ['', '## Genre references', ', '.join(result.get('genres', [])) or 'Custom selection.', '', '## Experience style review']
    for style in result.get('styles', []):
        lines += [f"- {style['title']}: {style['principle']}", f"  - Review gate: {style['gate']}"]
    lines += ['- ' + ' + '.join(w['styles']) + ': ' + w['review'] for w in result.get('style_reviews', [])]
    lines += ['', '## Suggested roles', ', '.join(result['roles']), '', '## Suggested skills', ', '.join(result['skills']), '', '## Before implementation', 'Confirm vision, scope, chosen parameters, state ownership, event contracts and test criteria. Obtain human approval and independent review.', '', result['limitations']]
    return '\n'.join(lines) + '\n'


def main():
    from tools.studio_director import ROUTES
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--genre', action='append', default=[])
    p.add_argument('--style', action='append', default=[])
    p.add_argument('--mechanic', action='append', default=[])
    p.add_argument('--exclude', action='append', default=[])
    p.add_argument('--add-dependencies', action='store_true')
    p.add_argument('--format', choices=['json', 'markdown'], default='json')
    a = p.parse_args()
    try:
        catalog = json.loads((ROOT / 'core/library/catalog.json').read_text(encoding='utf-8'))
        proposal = compose(catalog, ROUTES, a.mechanic, a.genre[0] if a.genre else None,
                           a.exclude, a.add_dependencies, extra_genres=a.genre[1:], styles=a.style)
    except (OSError, ValueError, KeyError, TypeError) as e:
        p.exit(2, f'Error: {e}\n')
    print(markdown(proposal) if a.format == 'markdown' else json.dumps(proposal, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
