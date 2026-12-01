import unittest
from tools.studio_experiments import loot, progression, cooldown, run, sweep


class ExperimentTests(unittest.TestCase):
    def test_loot_reproducible_and_conserved(self):
        args = ({'common': 99, 'rare': 1}, 'rare', 100, 10, 123)
        a = loot(*args)
        self.assertEqual(a, loot(*args))
        self.assertEqual(sum(a['counts'].values()), 1000)
        self.assertAlmostEqual(a['exact_session_success_probability'], 1-0.99**10)

    def test_hard_pity_guarantee(self):
        a = loot({'common': 999, 'rare': 1}, 'rare', 50, 10, 42, 10)
        self.assertEqual(a['sessions_without_target'], 0)
        self.assertEqual(a['exact_session_success_probability'], 1)
        self.assertGreaterEqual(a['counts']['rare'], 50)

    def test_pity_one_and_censoring(self):
        a = loot({'common': 99, 'rare': 1}, 'rare', 2, 3, 0, 1)
        self.assertEqual(a['counts']['rare'], 6)
        self.assertEqual(a['mean_first_hit_successful_sessions_only'], 1)
        b = loot({'common': 1000000, 'rare': 1}, 'rare', 1, 1, 0)
        self.assertEqual(b['sessions_without_target'], 1)
        self.assertIsNone(b['mean_first_hit_successful_sessions_only'])

    def test_loot_input_limits(self):
        for args in [({'x': 0}, 'x', 1, 1, 0), ({'x': 1}, 'y', 1, 1, 0),
                     ({'x': 1}, 'x', 10000, 1000, 0), ({'x': True}, 'x', 1, 1, 0)]:
            with self.assertRaises(ValueError):
                loot(*args)

    def test_progression_boundaries(self):
        a = progression([5, 10, 30], 5, 5, 3)
        self.assertEqual([m['first_tick'] for m in a['milestones']], [0, 1, None])
        self.assertEqual(a['final_xp'], 20)
        self.assertEqual(a['unlocked'], 2)
        self.assertIsNone(progression([10], 0, 0, 3)['milestones'][0]['first_tick'])

    def test_progression_rejects_bad_thresholds(self):
        for thresholds in ([], [10, 5], [5, 5], [0], [True]):
            with self.assertRaises(ValueError):
                progression(thresholds, 0, 1, 1)

    def test_cooldown_exact_boundary(self):
        a = cooldown(3, 10, 1)
        self.assertEqual((a['accepted'], a['rejected'], a['next_ready_tick']), (4, 6, 12))
        self.assertEqual(cooldown(3, 10, 3)['accepted'], 4)

    def test_sweep_single_parameter(self):
        params = {'hp': 100, 'damage': 30, 'armor': 5, 'interval_ms': 500}
        a = sweep('combat', params, 'armor', [0, 10, 30])
        self.assertEqual([c['result']['hits_to_defeat'] for c in a['cases']], [4, 5, None])
        self.assertEqual(params['armor'], 5)
        self.assertEqual(a['authorization'], 'none')

    def test_sweep_rejects_invalid_values(self):
        params = {'duration': 3, 'ticks': 10, 'attempt_every': 1}
        for parameter, values in [('bad', [1]), ('duration', [1, 1]), ('duration', [True]), ('duration', [0]), ('duration', [])]:
            with self.assertRaises(ValueError):
                sweep('cooldown', params, parameter, values)

    def test_envelope_supports_existing_models(self):
        self.assertEqual(run('stamina', {'capacity': 10, 'initial': 0, 'cost': 1, 'recovery': 0, 'ticks': 1, 'action_every': 1})['evidence'], 'reference-simulation-only')
