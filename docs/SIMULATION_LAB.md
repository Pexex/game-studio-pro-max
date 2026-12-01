# Mechanics Simulation Lab — first reference models

Three reproducible integer models, using only the Python standard library. They do not simulate an actual engine, execute agents, call models or approve a design.

Run from the framework checkout:

```bash
python -m tools.studio_simulate combat --input examples/simulation/combat.json
python -m tools.studio_simulate stamina --input examples/simulation/stamina.json
python -m tools.studio_simulate economy --input examples/simulation/economy.json
```

Copy an example to a private project and change parameters to compare scenarios. Each JSON result includes inputs, assumptions, evidence reference-simulation-only and authorization none.

| Model | Input | Rule and limits |
|---|---|---|
| combat | hp, damage, armor, interval_ms | Flat damage reduction, equal guaranteed hits; first hit at time zero. No crits, healing, misses, armor curve or animation delay. Null defeat time if effective damage is zero. |
| stamina | capacity, initial, cost, recovery, ticks, action_every | Attempt at tick zero and periodically, debit first, then recover up to cap. No cooldown or recovery delay. |
| economy | initial, income, expense, cap, ticks | Fixed income per tick, then cap, then all-or-nothing expense. No debt, market prices or dynamic production. |

Values are integers; ticks are abstract units defined by the project, limited to 10,000. Other fields have bounded nonnegative integer ranges (some require positive values). A tick is not automatically a second. The example combat case produces 25 damage per hit, four hits and 1,500 ms from the first hit to defeat. Stamina and economy outputs preserve accounting invariants; overflow is recorded separately.

Compare one variable at a time, document the model's limitations, and use engine tests and real playtests to evaluate the actual mechanic. The model is not evidence of fun, balance, economic inflation or physical realism.

Eight isolated unit tests passed locally, and the combat CLI was executed with its example JSON. See [VALIDATION.md](VALIDATION.md). Planned extensions: seeded loot/pity, cooldowns, progression, more detailed combat and ball trajectory models.
