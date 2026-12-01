# Mechanics Composer — deterministic local MVP

Compose a proposed gameplay design from the existing 73 mechanic patterns and 32 genre templates. The composer reads the canonical catalog and director route table. It never executes agents, modifies a project, creates tasks, invokes models or grants approval.

## Select and review

From the framework checkout:

```bash
python -m tools.studio_composer --genre sports-simulator
python -m tools.studio_composer --mechanic crafting
python -m tools.studio_composer --mechanic crafting --add-dependencies
python -m tools.studio_composer --genre cozy-farming --mechanic quest-state --mechanic save-checkpoint --exclude shop --format markdown
```

Repeat --mechanic or --exclude for individual IDs. A genre includes its suggested mechanic set; explicit exclusions remove suggestions. An explicit mechanic and exclusion for the same ID are rejected. Without --add-dependencies, missing dependencies are reported rather than silently added. With it, the tool adds reference prerequisites transitively but respects explicit exclusions. All output is a proposal and has authorization none.

## Reference rules

Original four dependency edges (not universal design laws): crafting requires inventory; gathering requires inventory; shop requires inventory and economy-sinks. Alternative designs such as direct crafting from a shared resource store are valid but must explicitly revise the reference assumption. The topological order puts prerequisites before dependents where present; it is not an effort estimate, full project schedule, or proof that a blocked mechanic can be implemented. Cyclic rules are rejected.

The original ten pairwise review prompts flag design questions when selected patterns interact: day-night + quest-state; day-night + save-checkpoint; loot-table + save-checkpoint; crafting + save-checkpoint; status-effects + cooldown; aim-and-charge + stamina; objective-score + save-checkpoint; procedural-layout + quest-state; relationship + dialogue-choice; health-damage + encounter-waves. These are potential tensions, not hard incompatibilities or an exhaustive analysis of game behavior.

## Outputs

JSON includes selected mechanics, added and excluded IDs, missing reference dependencies, review prompts, suggested ordering with role, route, pattern and prerequisites, and deduplicated roles and skills. Markdown is a GDD outline with unresolved parameters, interaction contracts and acceptance evidence marked TBD. It does not copy complete mechanic specifications. Save output manually in the private project vault, review the relevant pattern cards and fill in project-specific rules.

Use the listed domain to generate a separate proposal via studio_director, then the existing task CLI for approval and actual dependencies. Composer does not create task records or install roles. Use the selective installer to add roles/skills if needed. The suggested roles represent pattern routing owners and QA, not the full genre team or a recommendation to spawn all agents.

## Validation

`python -m unittest discover -s tests -p "test_studio_composer.py" -v`

Eight fixture tests cover missing dependencies, explicit expansion, exclusions, pairwise prompts, invalid selection, cycles, deterministic output and transitive closure. All passed locally; the source/test Git blobs match the published files. Separate structural checks matched every reference dependency, pairwise rule and catalog route to the published IDs. The complete repository CLI, real game implementations, native hosts and actual playtests remain unverified.

## Extended catalog rules

The catalog now provides additional dependency and interaction rules under composition_rules. They extend the built-in defaults without replacing them. The full library contains 19 reference dependency edges and 34 pairwise prompts; these are not exhaustive compatibility proofs. Example: `python -m tools.studio_composer --genre deckbuilder --add-dependencies --format markdown`. Experience-style cards are advisory references, not a Composer CLI option.

Five additional catalog-rule unit tests are available in `tests/test_studio_composer_catalog.py`; run all Composer tests with `python -m unittest discover -s tests -p 'test_studio_composer*.py' -v`. All 13 fixture tests passed in the expanded-library stage. Catalog reference checks and all 32 genre dependency closures were checked separately; see [VALIDATION.md](VALIDATION.md).
