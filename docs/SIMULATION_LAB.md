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

Eight isolated unit tests passed locally, and the combat CLI was executed with its example JSON. See [VALIDATION.md](VALIDATION.md). The advanced experiment runner below adds seeded loot/pity, cooldowns, progression and sensitivity sweeps.

## Advanced experiments

The new runner supports all six reference models and preserves the original CLI. It uses the standard library only.

```bash
python -m tools.studio_experiments loot --input examples/simulation/loot.json
python -m tools.studio_experiments loot --input examples/simulation/loot.json --sweep pity --values 0 10 20
python -m tools.studio_experiments progression --input examples/simulation/progression.json
python -m tools.studio_experiments cooldown --input examples/simulation/cooldown.json
python -m tools.studio_experiments combat --input examples/simulation/combat.json --sweep armor --values 0 5 10 30
```

| Model | Parameters | Assumptions |
|---|---|---|
| loot | weights, target, sessions, rolls, seed, pity | Positive integer weights, draws with replacement, reset per session; hard pity at Nth consecutive attempt without target, resets on target; 0 disables. Up to 200,000 draws per case. |
| progression | thresholds, initial_xp, xp_per_tick, ticks | Strictly increasing cumulative XP milestones, fixed gain at end of tick, no spending or branching prerequisites. |
| cooldown | duration, ticks, attempt_every | One ability, attempt at tick zero, no buffering or haste, ready at exact cooldown boundary. |

The loot model reports exact probability of at least one target in a session and observed session success rate, counts, forced replacements, failures and mean first hit among successful sessions only. The latter excludes sessions without a hit and is not an unconditional expected waiting time. Same seed and parameters reproduce the reference run in the tested runtime; do not interpret sample frequencies as actual player behavior.

### Reproduced example

1,000 sessions × 20 rolls, target weight 5 of 100, seed 42:

| Pity | Exact success probability | Observed success | Sessions without target | Total target drops |
|---|---:|---:|---:|---:|
| 0 (disabled) | 64.1514% | 65.4% | 346 | 1006 |
| 10 | 100% | 100% | 0 | 2258 |
| 20 | 100% | 100% | 0 | 1352 |

Hard pity changes the supply of target rewards as well as the maximum drought. The guarantee applies to this model, not arbitrary games.

### Sensitivity analysis

Supply --sweep with an existing integer parameter and --values with 1–20 unique integers. Baseline and cases are returned in JSON, changing only that parameter. The same random seed is used unless seed is the parameter. Compare results against the approved design goal; there is no automatic optimum, multi-variable optimization, or proof of balance.

Ticks are abstract project-defined units; they are not necessarily seconds. No engine simulation, playtest, real market or user data. Sports physics, multi-variable optimization, advanced combat and engine validation remain pending.

## Combat and physics extension

[Advanced Combat & Physics Lab](COMBAT_PHYSICS_LAB.md) adds a seeded stationary-target combat model, comparison of up to eight builds and analytical projectile trajectories with net clearance and ideal vertical rebound. Existing CLI commands are unchanged. The new module is a separate reference CLI; it is not integrated into the sensitivity runner or a game engine. 29 simulation tests passed (18 regression plus 11 new).
