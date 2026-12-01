import math
import unittest
from tools.studio_combat_physics import duel, compare, projectile


class CombatPhysicsTests(unittest.TestCase):
    def setUp(self):
        self.scenario = dict(hp=100, armor=5, resistance_bp=2500, attempts=10, sessions=50, seed=42)
        self.build = dict(physical=25, magical=20, hit_bp=10000, crit_bp=0,
                          crit_multiplier_bp=20000, interval_ms=500)

    def test_mitigation_and_first_hit(self):
        r = duel(**self.scenario, **self.build)
        self.assertEqual(r['normal_damage'], 35)
        self.assertEqual(r['mean_defeat_ms_success_only'], 1000)
        self.assertEqual(r['defeated'], 50)

    def test_critical_after_mitigation(self):
        r = duel(**self.scenario, **{**self.build, 'crit_bp': 10000})
        self.assertEqual(r['critical_damage'], 70)
        self.assertEqual(r['mean_defeat_ms_success_only'], 500)

    def test_misses_and_censoring(self):
        r = duel(**self.scenario, **{**self.build, 'hit_bp': 0})
        self.assertEqual(r['not_defeated'], 50)
        self.assertIsNone(r['mean_defeat_ms_success_only'])

    def test_seed_and_expected_damage(self):
        b = {**self.build, 'hit_bp': 8000, 'crit_bp': 2500}
        a = duel(**self.scenario, **b)
        self.assertEqual(a, duel(**self.scenario, **b))
        self.assertAlmostEqual(a['expected_damage_per_attempt'], 35)

    def test_compare_equal_builds(self):
        r = compare({'B': self.build, 'A': self.build}, self.scenario)
        self.assertEqual([x['build'] for x in r['builds']], ['A', 'B'])
        self.assertEqual(r['builds'][0]['result'], r['builds'][1]['result'])

    def test_invalid_combat(self):
        with self.assertRaises(ValueError):
            duel(**{**self.scenario, 'sessions': 10000, 'attempts': 1000}, **self.build)
        with self.assertRaises(ValueError):
            compare({'bad': {**self.build, 'hp': 1}}, self.scenario)

    def test_projectile_45_degrees(self):
        r = projectile(10, 45, 0, 10)
        self.assertAlmostEqual(r['range_m'], 10)
        self.assertAlmostEqual(r['flight_seconds'], math.sqrt(2))
        self.assertAlmostEqual(r['apex_m'], 2.5)
        self.assertAlmostEqual(r['impact_speed_m_s'], 10)

    def test_net_clearance_and_block(self):
        self.assertEqual(projectile(10, 45, 0, 10, 5, 2)['net_state'], 'clears')
        self.assertEqual(projectile(10, 45, 0, 10, 5, 3)['net_state'], 'intersects-or-touches')
        self.assertEqual(projectile(10, 45, 0, 10, 11, 2)['net_state'], 'lands-before-net')

    def test_downward_launch_ground(self):
        r = projectile(10, -45, 0, 10)
        self.assertEqual(r['flight_seconds'], 0)
        self.assertEqual(r['range_m'], 0)

    def test_rebound(self):
        r = projectile(10, 45, 0, 10, restitution=0.5)
        self.assertAlmostEqual(r['ideal_rebound_height_m'], 0.625)

    def test_invalid_physics(self):
        for kwargs in ({'speed': float('nan')}, {'speed': True}, {'gravity': 0}, {'restitution': 1.1}):
            with self.assertRaises(ValueError):
                projectile(**{**dict(speed=10, angle_deg=45, height=1), **kwargs})
