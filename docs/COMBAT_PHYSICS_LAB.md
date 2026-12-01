# Advanced Combat & Physics Lab

The new local module preserves all six previous simulation models and adds three operations: duel, compare, projectile. Only the Python standard library is required.

## Run

```bash
python -m tools.studio_combat_physics compare --input examples/simulation/build-comparison.json
python -m tools.studio_combat_physics projectile --input examples/simulation/projectile.json
```

For duel, use a flat JSON object combining scenario and build fields. The compare operation accepts one common scenario and 1–8 named builds. Each build is limited to 200,000 attack attempts across sessions. All three operations return a JSON reference result, not approval.

## Combat

The scenario specifies hp, armor, resistance_bp, attempts, sessions, seed. A build specifies physical, magical, hit_bp, crit_bp, crit_multiplier_bp, interval_ms. Basis points: 10000 = 100%, 20000 multiplier = 2x. Hit probability already includes the chance of missing; separate evasion/parry/block state is not modeled.

Normal damage is max(0, physical - armor) + floor(magical * (1 - resistance_bp/10000)). The critical multiplier applies to total mitigated damage, rounded down. Hit and critical rolls are independent; the critical roll affects only hits. The target cannot retaliate, move or heal. Each attempt consumes two RNG draws even after defeat, so builds receive aligned random draws for a common seed, session and attempt index. The budget is the same number of attempts, not equal elapsed time.

The report includes expected damage per attempt before target defeat (analytical), observed defeats and failures, and mean time to defeat among successful sessions only (simulation). First attack is at time zero. The successful-only mean excludes censored attempts; it cannot be interpreted alone as overall superiority.

### Executed example

Common target: 100 HP, flat armor 5, magical resistance 25%; 1,000 sessions with 10 attempts each, seed 42.

| Build | Physical / magical | Hit / crit | Interval | Expected damage/attempt | Successful sessions | Mean defeat time |
|---|---|---|---|---|---|---|
| steady | 25 / 20 | 100% / 0% | 500 ms | 35 | 1000/1000 | 1000 ms |
| burst | 50 / 0 | 70% / 40% | 750 ms | 44.1 | 1000/1000 | 1753.5 ms |

Both use 2x critical multiplier. These are fictional builds with arbitrary reference parameters, not a recommendation about a real game.

## Projectile

Input units: speed m/s, angle_deg degrees, height m, gravity m/s², net_distance m, net_height m, restitution in [0,1]. Defaults: gravity 9.81, net disabled at distance 0, restitution 0.

Analytical constant-gravity trajectory: x = vx*t; y = height + vy*t - g*t²/2. Solve first ground contact and calculate apex, unobstructed range, impact speed and ideal vertical rebound height. The net is a diagnostic plane only: clearance is computed when the trajectory reaches it before or at ground contact, and a point touching the top is classified as intersecting. No net collision response is applied. There is no air drag, spin, wind, ball radius, racket impact, sand friction, three-dimensional motion or court scoring. Rebound is an optional generic physics idealization, not an assumption about any particular sport.

The example uses illustrative (not official court) values: 15 m/s at 15 degrees from 2 m height; net at 8 m, height 1.7 m. Results: flight 1.146989 s, range 16.618596 m, apex 2.768203 m, impact 16.255461 m/s, net clearance 0.948223 m. Restitution zero produces no vertical rebound.

## Validation

29 tests passed in the local simulation directory (18 regression plus 11 new). Both example commands ran. Six Python blobs were compared with the published tree. See [VALIDATION.md](VALIDATION.md). No engine physics, athlete measurements, native agents or complete repository integration were validated. Before sports use, compare drag/spin, three-dimensional trajectories and collision behavior against real measurements and approved rules.
