# Game Design Atlas — compact catalog search

Browse the 73 mechanic patterns, 32 genre templates and 16 experience styles using catalog metadata, without opening all Markdown bodies. This tool is local, read-only and uses only the Python standard library.

## Examples

From the framework checkout:

```bash
python -m tools.studio_atlas --kind mechanics --category cards
python -m tools.studio_atlas --kind mechanics --genre metroidvania
python -m tools.studio_atlas --kind styles --query recovery
python -m tools.studio_atlas --query combat --limit 10
python -m tools.studio_atlas --query combat --limit 10 --offset 10
```

Kinds: all, mechanics, genres, styles. Category and genre membership filters apply only to mechanics; they can be intersected. Genre membership is the explicit preset selection, not a computed dependency closure. Queries match all whitespace-separated terms as substrings across available metadata, with case and accent normalization. English catalog content is not automatically translated. Results are sorted by kind and ID, not relevance. This is not semantic search.

JSON output contains compact items with canonical paths, total, next_offset and authorization none. Default page size 20; maximum 100. Search never reads full pattern bodies, runs an agent or opens private project data. Select a returned reference, read its card if needed, and pass the relevant IDs to the [Mechanics Composer](MECHANICS_COMPOSER.md). These are independent CLI tools; MCP exposure remains future work.

## Validation

Five unit tests cover pagination, normalized text search, intersecting filters, style lookup and invalid input. These ran with the 18 Composer/Hybrid tests in a local fixture suite (23 passed). Full repository and native-host execution are not yet verified.
