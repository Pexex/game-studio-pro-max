# Game mechanics and genre library

73 engine-neutral mechanic patterns and 32 genre templates. Browse [mechanics](../vault/04-Patterns/Mechanics/INDEX.md) or [genres](../vault/08-Templates/Genres/INDEX.md). Machine-readable metadata: [catalog.json](../core/library/catalog.json). These are original proposals; no engine code, balance claims, model calls or paid services.

## Workflow

1. Select a genre template or combine only relevant sections. Review its experience hypothesis, team and suggested vertical slice.
2. Select mechanics individually using the short index. Read the full pattern only when needed. Specify actual parameters, interactions, dependencies and acceptance criteria in your private GDD.
3. Copy only selected Markdown cards into the private project (e.g. Mechanics/), then include the copied files through the existing context pack or studio_context MCP tool. The catalog does not alter the project automatically.
4. Use the listed route with studio_director.py to propose a task, obtain producer approval, implement a graybox and obtain independent QA. Related patterns are suggestions, not mandatory dependencies.
5. Record observed evidence and approved variants in the private vault. Keep project-specific changes separate from generic reference patterns.

The installed profiles and routes are advisory; verify target engine, native client and actual test behavior. Future engine-specific examples may be developed after a pilot proves the patterns useful.

Use [Mechanic.md](../vault/08-Templates/Mechanic.md) to contribute a new original pattern or document a project-specific variant. When copying a card to another vault, its repository-relative links may no longer resolve; keep the canonical source path or link, and copy only needed related patterns. Genre teams are starting suggestions: optional mechanic adoption can require adding a specialist. Use the listed director route to confirm ownership.

For deterministic selection, dependency checks and GDD outline generation, see [Mechanics Composer](MECHANICS_COMPOSER.md).

## Experience overlays

16 [style references](../vault/08-Templates/Styles/INDEX.md) distinguish the desired experience from genre and mechanic. Select multiple genres and style references through the Composer's repeatable options. Styles add review principles and gates; they do not automatically change game rules. The extended catalog contains 19 reference dependency edges and 34 pairwise review prompts (including the original built-in rules). New patterns remain specifications, not engine implementations.

Use [Game Design Atlas](GAME_DESIGN_ATLAS.md) for compact, paginated catalog queries before selecting full cards.

## Engine implementation candidates

The first [Godot Mechanics Lab pack](IMPLEMENTATION_LIBRARY.md) contains five GDScript component candidates and an interactive training example. Engine execution is pending; the underlying patterns remain independently reusable. The separate implementation catalog is at core/library/implementations.json.
