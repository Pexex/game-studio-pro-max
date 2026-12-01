"""Bounded combat comparisons and idealized projectile reference calculations."""
import argparse
import json
import math
from pathlib import Path
import random

from tools.studio_simulate import integer


def duel(hp, physical, magical, armor, resistance_bp, hit_bp, crit_bp,
         crit_multiplier_bp, interval_ms, attempts, sessions, seed):
    integer('hp', hp, 1)
    integer('physical', physical)
    integer('magical', magical)
    integer('armor', armor)
    for name, value in [('resistance_bp', resistance_bp), ('hit_bp', hit_bp), ('crit_bp', crit_bp)]:
        integer(name, value, 0, 10000)
    integer('crit_multiplier_bp', crit_multiplier_bp, 10000, 50000)
    integer('interval_ms', interval_ms, 1)
    integer('attempts', attempts, 1, 1000)
    integer('sessions', sessions, 1, 10000)
    integer('seed', seed, 0, 2**32-1)
    if attempts * sessions > 200000:
        raise ValueError('Maximum 200000 attacks per build')
    normal = max(0, physical-armor) + magical*(10000-resistance_bp)//10000
    critical = normal*crit_multiplier_bp//10000
    rng = random.Random(seed)
    times = []
    for _ in range(sessions):
        remaining = hp
        first = None
        for attempt in range(attempts):
            # Consume both draws even after defeat to align comparison scenarios.
            hit = rng.randrange(10000) < hit_bp
            crit = rng.randrange(10000) < crit_bp
            if remaining > 0 and hit:
                remaining -= critical if crit else normal
                if remaining <= 0:
                    first = attempt*interval_ms
        if first is not None:
            times.append(first)
    return {'normal_damage': normal, 'critical_damage': critical,
            'expected_damage_per_attempt': hit_bp/10000*(normal+(critical-normal)*crit_bp/10000),
            'defeated': len(times), 'not_defeated': sessions-len(times),
            'observed_defeat_rate': len(times)/sessions,
            'mean_defeat_ms_success_only': sum(times)/len(times) if times else None,
            'assumptions': 'Stationary target, flat physical armor, magical resistance, floor rounding, independent hit and crit rolls, crit after mitigation, first attempt at t=0. No retaliation, healing or movement.'}


def compare(builds, scenario):
    if not isinstance(builds, dict) or not 1 <= len(builds) <= 8 or not isinstance(scenario, dict):
        raise ValueError('Provide 1..8 named builds and a scenario')
    if set(scenario) != {'hp', 'armor', 'resistance_bp', 'attempts', 'sessions', 'seed'}:
        raise ValueError('Scenario must contain target, attempts, sessions and seed fields')
    keys = {'physical', 'magical', 'hit_bp', 'crit_bp', 'crit_multiplier_bp', 'interval_ms'}
    rows = []
    for name, build in sorted(builds.items()):
        if not isinstance(name, str) or not 1 <= len(name) <= 64 or not isinstance(build, dict) or set(build) != keys:
            raise ValueError('Invalid build name or fields')
        rows.append({'build': name, 'inputs': build, 'result': duel(**scenario, **build)})
    return {'scenario': scenario, 'builds': rows, 'limitations': 'Same attack-count budget and random draws per attempt, not equal elapsed-time budget; successful-only times exclude censored sessions. No automatic best build.'}


def number(name, value, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f'{name} must be between {low} and {high}')
    return float(value)


def projectile(speed, angle_deg, height, gravity=9.81, net_distance=0, net_height=0, restitution=0):
    speed = number('speed', speed, 0.01, 200)
    angle_deg = number('angle_deg', angle_deg, -89, 89)
    height = number('height', height, 0, 100)
    gravity = number('gravity', gravity, 0.1, 30)
    net_distance = number('net_distance', net_distance, 0, 10000)
    net_height = number('net_height', net_height, 0, 100)
    restitution = number('restitution', restitution, 0, 1)
    vx = speed*math.cos(math.radians(angle_deg))
    vy = speed*math.sin(math.radians(angle_deg))
    impact = math.sqrt(vy*vy+2*gravity*height)
    # Stable positive root even for steep downward launches near ground.
    flight = (2*height/(impact-vy) if vy < 0 else (vy+impact)/gravity)
    distance = vx*flight
    clearance = None
    net_state = 'not-configured' if net_distance == 0 else 'lands-before-net'
    if net_distance > 0 and net_distance <= distance:
        t = net_distance/vx
        clearance = height+vy*t-0.5*gravity*t*t-net_height
        net_state = 'clears' if clearance > 0 else 'intersects-or-touches'
    return {'flight_seconds': flight, 'range_m': distance,
            'apex_m': height+max(0, vy)**2/(2*gravity),
            'impact_speed_m_s': math.hypot(vx, impact),
            'ideal_rebound_height_m': (impact*restitution)**2/(2*gravity),
            'net_clearance_m': clearance, 'net_state': net_state,
            'assumptions': 'SI units, point mass, flat ground, constant gravity, no drag, spin, wind or ball radius. Net check does not change trajectory; range is unobstructed. Rebound is vertical-only idealization, not a sports rule.'}


MODELS = {'duel': duel, 'compare': compare, 'projectile': projectile}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model', choices=sorted(MODELS))
    p.add_argument('--input', required=True)
    a = p.parse_args()
    try:
        with Path(a.input).open('rb') as stream:
            raw = stream.read(16385)
        if len(raw) > 16384:
            raise ValueError('Input exceeds 16 KiB')
        inputs = json.loads(raw.decode('utf-8-sig'))
        if not isinstance(inputs, dict):
            raise ValueError('Expected JSON object')
        result = MODELS[a.model](**inputs)
    except (OSError, ValueError, TypeError) as exc:
        p.exit(2, f'Error: {exc}\n')
    print(json.dumps({'model': a.model, 'inputs': inputs, 'result': result,
                      'authorization': 'none', 'evidence': 'reference-simulation-only'}, allow_nan=False, indent=2))


if __name__ == '__main__':
    main()
