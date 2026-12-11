# SPDX-License-Identifier: AGPL-3.0-or-later
"""Regression checks for UART endpoint directions on the v3.2 board."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class UartCrossingTests(unittest.TestCase):
    def test_u5_uses_pin_swap_for_straight_rak_and_gnss_copper(self):
        rak = (ROOT / "firmware/u5/src/rak_uart.c").read_text()
        gnss = (ROOT / "firmware/u5/src/gnss_lpuart.c").read_text()
        self.assertIn("u5_uart_init_swapped(&rak", rak)
        self.assertIn("u5_uart_init_swapped(&gnss", gnss)

    def test_s3_gpio_roles_follow_the_u5_s3_copper(self):
        source = (ROOT / "firmware/s3/src/u5_link.c").read_text()
        tx = re.search(r"#define\s+U5_TX_GPIO\s+(\d+)", source)
        rx = re.search(r"#define\s+U5_RX_GPIO\s+(\d+)", source)
        self.assertIsNotNone(tx)
        self.assertIsNotNone(rx)
        # U5 PA2/TX is copper-connected to S3 GPIO41; U5 PA3/RX to GPIO42.
        self.assertEqual((int(tx.group(1)), int(rx.group(1))), (42, 41))

    def test_pin_map_records_the_firmware_crossing_scheme(self):
        pinmap = (ROOT / "hardware/release/v3/electrical/PIN-MAP.csv").read_text()
        self.assertIn("USART1 TX/RX; firmware enables TX/RX pin swap", pinmap)
        self.assertIn("LPUART1_TX/RX; firmware enables TX/RX pin swap", pinmap)
        self.assertIn("GPIO41/42 (MTDI/MTMS) UART2; firmware uses GPIO41=RX GPIO42=TX", pinmap)


if __name__ == "__main__":
    unittest.main()
