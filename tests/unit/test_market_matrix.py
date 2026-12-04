# SPDX-License-Identifier: AGPL-3.0-or-later
import unittest
from pathlib import Path

from tools.compliance.check_market_matrix import check

ROOT = Path(__file__).resolve().parents[2]


class MarketMatrixTests(unittest.TestCase):
    def test_initial_matrix_has_no_enabled_market(self):
        self.assertEqual(check(ROOT / "hardware/release/v3/compliance/MARKET-MATRIX.csv"), [])


if __name__ == "__main__":
    unittest.main()
