import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'custom_addons/bingebay/models'))
from policy import paid, term, results


class Policy(unittest.TestCase):
    now = datetime(2024, 1, 31, 12)

    def test_month_and_renewal(self):
        _, leap = term('month', self.now, 0)
        self.assertEqual(leap, datetime(2024, 2, 29, 12))
        self.assertEqual(term('year', self.now, 0, leap), (leap, datetime(2025, 2, 28, 12)))

    def test_rent_and_buy(self):
        self.assertEqual(term('rent', self.now, 48)[1], datetime(2024, 2, 2, 12))
        self.assertFalse(term('buy', self.now, 0)[1])
        with self.assertRaises(ValueError):
            term('rent', self.now, 0)

    def test_payment(self):
        for state in ('pending', 'authorized', 'cancel', 'error'):
            self.assertFalse(paid(state, 'sale', 5, 0))
        self.assertFalse(paid('done', 'draft', 5, 0))
        self.assertFalse(paid('done', 'sale', 5, -1))
        self.assertTrue(paid('done', 'sale', 5, 0))

    def test_income(self):
        self.assertEqual(results(100, 30, 10), (70, 60, 60))
        self.assertEqual(results(0, 30, 0), (-30, -30, 0))


if __name__ == '__main__':
    unittest.main()
