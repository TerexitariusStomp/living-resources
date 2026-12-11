# SPDX-License-Identifier: AGPL-3.0-or-later
import json
import tempfile
import unittest
from pathlib import Path

from tools.compliance.regulatory import RegulatoryProfile, assert_profile

ROOT = Path(__file__).resolve().parents[2]


class RegulatoryProfileTests(unittest.TestCase):
    def test_current_us_profile_is_technically_valid_but_blocked_from_sale(self):
        profile = RegulatoryProfile.load(ROOT / "firmware/common/profiles/us-dts.json")
        self.assertEqual(profile.market, "US")
        self.assertEqual(profile.lora_mode, "us-dts-500k-sf8")
        self.assertEqual(profile.hardware_sku, "RAK3172-T-9-SM-NI")
        technical_errors = profile.validate_radio_parameters()
        self.assertIn("antenna identity is required", technical_errors)
        self.assertIn("antenna gain is required", technical_errors)
        with self.assertRaisesRegex(ValueError, "not sale-enabled"):
            assert_profile(ROOT / "firmware/common/profiles/us-dts.json")

    def test_engineering_profile_is_blocked(self):
        with self.assertRaises(ValueError):
            assert_profile(ROOT / "firmware/common/profiles/historical/us-rf-pad-engineering.json")

    def test_raw_us_sf12_is_rejected(self):
        profile = RegulatoryProfile.load(ROOT / "firmware/common/profiles/us-dts.json")
        raw = profile.__dict__.copy()
        raw["lora_band"] = profile.lora_band.__dict__.copy()
        raw["channels"] = list(raw["channels"])
        raw["lora_mode"] = "raw-fixed-125k"
        raw["bandwidth_hz"] = 125000
        raw["spreading_factor"] = 12
        with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
            json.dump(raw, f)
            f.flush()
            with self.assertRaises(ValueError):
                assert_profile(f.name)


if __name__ == "__main__":
    unittest.main()
