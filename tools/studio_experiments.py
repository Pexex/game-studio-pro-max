"""Bounded reference experiments and one-variable sensitivity sweeps."""
import argparse
import json
import math
from pathlib import Path
import random

from tools.studio_simulate import MODELS, integer


def loot(weights, target, sessions, rolls, seed, pity=0):
    if not isinstance(weights, dict) or not 1 <= len(weights) <= 32:
        raise ValueError('Provide 1..32 weighted entries')
    for name, weight in weights.items():
        if not isinstance(name, str) or not 1 <= len(name) <= 64:
            raise ValueError('Invalid entry name')
        integer('weight', weight, 1)
    if target not in weights:
        raise ValueError('Unknown target')
    integer('sessions', sessions, 1, 10000)
    integer('rolls', rolls, 1, 1000)
    integer('seed', seed, 0, 2**32-1)
    integer('pity', pity, 0, 1000)
    if sessions * rolls > 200000:
        raise ValueError('Maximum 200000 draws per experiment')
    total = sum(weights.values())
    names = sorted(weights)
    rng = random.Random(seed)
    counts = dict.fromkeys(names, 0)
    first_hits = []
    forced = 0
    for _ in range(sessions):
        streak = 0
        first = None
        for attempt in range(1, rolls+1):
            value = rng.randrange(total)
            winner = names[-1]
            for name in names:
                value -= weights[name]
                if value < 0:
                    winner = name
                    break
            if pity and streak == pity-1:
                if winner != target:
                    forced += 1
                winner = target
            counts[winner] += 1
            if winner == target:
                streak = 0
                if first is None:
                    first = attempt
            else:
                streak += 1
        if first is not None:
            first_hits.append(first)
    p = weights[target] / total
    exact = 1.0 if (pity and rolls >= pity) or p == 1 else -math.expm1(rolls * math.log1p(-p))
    return {'counts': counts, 'base_target_probability': p,
            'exact_session_success_probability': exact,
            'observed_session_success_rate': len(first_hits)/sessions,
            'sessions_without_target': sessions-len(first_hits),
            'mean_first_hit_successful_sessions_only': sum(first_hits)/len(first_hits) if first_hits else None,
            'forced_replacements': forced,
            'assumptions': 'Independent reset sessions; weighted draws with replacement; hard pity forces target at the Nth draw since reset, zero disables pity. Target resets streak. No soft pity or shared inventory.'}


def progression(thresholds, initial_xp, xp_per_tick, ticks):
    if not isinstance(thresholds, list) or not 1 <= len(thresholds) <= 100:
        raise ValueError('Provide 1..100 cumulative thresholds')
    for x in thresholds:
        integer('threshold', x, 1)
    if thresholds != sorted(set(thresholds)):
        raise ValueError('Thresholds must be strictly increasing')
    integer('initial_xp', initial_xp)
    integer('xp_per_tick', xp_per_tick)
    integer('ticks', ticks, 1, 10000)
    final = initial_xp + xp_per_tick*ticks
    milestones = []
    for x in thresholds:
        delta = x-initial_xp
        tick = 0 if delta <= 0 else ((delta+xp_per_tick-1)//xp_per_tick if xp_per_tick else None)
        milestones.append({'threshold': x, 'first_tick': tick if tick is not None and tick <= ticks else None})
    return {'final_xp': final, 'unlocked': sum(x <= final for x in thresholds), 'milestones': milestones,
            'assumptions': 'Cumulative XP, fixed gain at end of each tick; no spending, level reset, XP caps or branching prerequisites.'}


def cooldown(duration, ticks, attempt_every):
    integer('duration', duration, 1, 10000)
    integer('ticks', ticks, 1, 10000)
    integer('attempt_every', attempt_every, 1, 10000)
    ready = 0
    accepted = rejected = 0
    for tick in range(0, ticks, attempt_every):
        if tick >= ready:
            accepted += 1
            ready = tick + duration
        else:
            rejected += 1
    return {'accepted': accepted, 'rejected': rejected, 'next_ready_tick': ready,
            'assumptions': 'One ability, attempts from tick zero; cooldown starts on accepted action; ready at exact boundary; no buffering, haste, charges or pause.'}


ALL_MODELS = {**MODELS, 'loot': loot, 'progression': progression, 'cooldown': cooldown}


def run(model, inputs):
    if model not in ALL_MODELS or not isinstance(inputs, dict):
        raise ValueError('Unknown model or invalid input object')
    return {'model': model, 'inputs': inputs.copy(), 'result': ALL_MODELS[model](**inputs),
            'evidence': 'reference-simulation-only', 'authorization': 'none'}


def sweep(model, inputs, parameter, values):
    if not isinstance(inputs, dict) or parameter not in inputs or type(inputs[parameter]) is not int:
        raise ValueError('Choose an existing integer parameter')
    if not isinstance(values, list) or not 1 <= len(values) <= 20 or any(type(v) is not int for v in values):
        raise ValueError('Provide 1..20 integer values')
    if len(set(values)) != len(values):
        raise ValueError('Duplicate sweep values')
    baseline = run(model, inputs)
    cases = [run(model, {**inputs, parameter: v}) for v in values]
    return {'parameter': parameter, 'baseline': baseline, 'cases': cases,
            'authorization': 'none', 'evidence': 'reference-simulation-only',
            'limitations': 'One variable at a time; no optimization or player evidence. For loot, the same seed is reused unless seed itself is swept.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model', choices=sorted(ALL_MODELS))
    p.add_argument('--input', required=True)
    p.add_argument('--sweep')
    p.add_argument('--values', nargs='+', type=int)
    a = p.parse_args()
    try:
        with Path(a.input).open('rb') as stream:
            raw = stream.read(16385)
        if len(raw) > 16384:
            raise ValueError('Input exceeds 16 KiB')
        inputs = json.loads(raw.decode('utf-8-sig'))
        if (a.sweep is None) != (a.values is None):
            raise ValueError('Use --sweep and --values together')
        result = run(a.model, inputs) if a.sweep is None else sweep(a.model, inputs, a.sweep, a.values)
    except (OSError, ValueError, TypeError) as exc:
        p.exit(2, f'Error: {exc}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
