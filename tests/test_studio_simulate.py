import unittest
from tools.studio_simulate import combat, stamina, economy, simulate


class SimulationTests(unittest.TestCase):
    def test_combat_first_hit_and_ceiling(self):
        r = combat(100, 30, 5, 500)
        self.assertEqual((r['damage_per_hit'], r['hits_to_defeat'], r['time_to_defeat_ms']), (25, 4, 1500))
        self.assertEqual(combat(1, 30, 5, 500)['time_to_defeat_ms'], 0)

    def test_invulnerable_target(self):
        self.assertIsNone(combat(100, 5, 5, 500)['hits_to_defeat'])
        self.assertIsNone(combat(100, 0, 5, 500)['time_to_defeat_ms'])

    def test_stamina_ledger(self):
        r = stamina(10, 10, 4, 1, 6, 1)
        self.assertEqual(r['accepted'] + r['rejected'], 6)
        self.assertGreater(r['rejected'], 0)
        self.assertEqual(r['final_stamina'], 10 - r['spent'] + r['recovered'])

    def test_stamina_cap_and_zero_recovery(self):
        self.assertEqual(stamina(10, 10, 1, 10, 3, 1)['final_stamina'], 10)
        self.assertEqual(stamina(10, 0, 1, 0, 3, 1)['accepted'], 0)

    def test_economy_ledger_and_overflow(self):
        r = economy(8, 5, 3, 10, 4)
        self.assertGreater(r['overflow'], 0)
        self.assertEqual(r['final_balance'], 8 + r['income_total'] - r['expense_paid'] - r['overflow'])
        self.assertLessEqual(r['final_balance'], 10)

    def test_economy_skips_expense_without_debt(self):
        r = economy(0, 1, 3, 10, 2)
        self.assertEqual((r['skipped_expenses'], r['expense_paid'], r['final_balance']), (2, 0, 2))

    def test_invalid_parameters(self):
        for fn, args in [(combat, (0, 1, 0, 1)), (combat, (1, True, 0, 1)),
                         (stamina, (1, 2, 1, 0, 1, 1)), (stamina, (1, 0, 1, 0, 10001, 1)),
                         (economy, (0, -1, 0, 1, 1))]:
            with self.assertRaises(ValueError):
                fn(*args)

    def test_deterministic_proposal_envelope(self):
        params = dict(hp=100, damage=30, armor=5, interval_ms=500)
        a = simulate('combat', params)
        self.assertEqual(a, simulate('combat', params))
        self.assertEqual(a['authorization'], 'none')
        self.assertEqual(a['evidence'], 'reference-simulation-only')
