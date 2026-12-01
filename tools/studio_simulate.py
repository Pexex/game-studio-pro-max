"""Small deterministic reference models; results are not playtest evidence."""
import argparse
import json
from pathlib import Path


def integer(name, value, minimum=0, maximum=1_000_000):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f'{name} must be an integer in {minimum}..{maximum}')
    return value


def combat(hp, damage, armor, interval_ms):
    integer('hp', hp, 1)
    integer('damage', damage)
    integer('armor', armor)
    integer('interval_ms', interval_ms, 1)
    effective = max(0, damage - armor)
    hits = (hp + effective - 1) // effective if effective else None
    return {'damage_per_hit': effective, 'hits_to_defeat': hits,
            'time_to_defeat_ms': (hits - 1) * interval_ms if hits is not None else None,
            'assumptions': 'Flat mitigation, identical guaranteed hits, first hit at t=0; no healing, crits or misses.'}


def stamina(capacity, initial, cost, recovery, ticks, action_every):
    integer('capacity', capacity, 1)
    integer('initial', initial, 0, capacity)
    integer('cost', cost, 1)
    integer('recovery', recovery)
    integer('ticks', ticks, 1, 10000)
    integer('action_every', action_every, 1)
    value = initial
    accepted = rejected = spent = recovered = 0
    for tick in range(ticks):
        if tick % action_every == 0:
            if value >= cost:
                value -= cost
                accepted += 1
                spent += cost
            else:
                rejected += 1
        gain = min(recovery, capacity - value)
        value += gain
        recovered += gain
    return {'accepted': accepted, 'rejected': rejected, 'final_stamina': value,
            'spent': spent, 'recovered': recovered,
            'assumptions': 'One attempt at tick 0 and every action_every ticks; debit before recovery each tick; no recovery delay.'}


def economy(initial, income, expense, cap, ticks):
    integer('cap', cap, 1)
    integer('initial', initial, 0, cap)
    integer('income', income)
    integer('expense', expense)
    integer('ticks', ticks, 1, 10000)
    balance = initial
    paid = skipped = overflow = 0
    for _ in range(ticks):
        total = balance + income
        overflow += max(0, total - cap)
        balance = min(cap, total)
        if balance >= expense:
            balance -= expense
            paid += expense
        else:
            skipped += 1
    return {'final_balance': balance, 'income_total': income * ticks,
            'expense_paid': paid, 'skipped_expenses': skipped, 'overflow': overflow,
            'assumptions': 'Fixed income, then cap, then all-or-nothing expense per tick; no borrowing, market or price dynamics.'}


MODELS = {'combat': combat, 'stamina': stamina, 'economy': economy}


def simulate(model, inputs):
    if model not in MODELS or not isinstance(inputs, dict):
        raise ValueError('Unknown model or invalid input object')
    return {'model': model, 'inputs': inputs.copy(), 'result': MODELS[model](**inputs),
            'evidence': 'reference-simulation-only', 'authorization': 'none'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model', choices=sorted(MODELS))
    p.add_argument('--input', required=True, help='JSON object file with model parameters')
    a = p.parse_args()
    try:
        with Path(a.input).open('rb') as stream:
            raw = stream.read(16385)
        if len(raw) > 16384:
            raise ValueError('Input exceeds 16 KiB')
        result = simulate(a.model, json.loads(raw.decode('utf-8-sig')))
    except (OSError, ValueError, TypeError) as exc:
        p.exit(2, f'Error: {exc}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
