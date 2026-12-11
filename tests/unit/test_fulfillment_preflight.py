# SPDX-License-Identifier: AGPL-3.0-or-later
import csv
import json
import tempfile
import unittest
from pathlib import Path

from tools.compliance.fulfillment_preflight import check_fulfillment


ROOT = Path(__file__).resolve().parents[2]
RELEASE = ROOT / "hardware/release/v3"


class FulfillmentPreflightTests(unittest.TestCase):
    def test_current_candidate_is_blocked_from_sale(self):
        errors = check_fulfillment(RELEASE, "US")
        self.assertTrue(any("does not permit sale" in error for error in errors))
        self.assertTrue(any("not sale-enabled" in error for error in errors))
        self.assertTrue(any("release gate(s) remain unchecked" in error for error in errors))

    def test_unknown_market_fails_closed(self):
        errors = check_fulfillment(RELEASE, "ZZ")
        self.assertTrue(any("has no market-matrix row" in error for error in errors))

    def test_preflight_accepts_a_complete_fixture(self):
        required = (
            "country", "status", "radio_band", "firmware_profile", "module_sku",
            "antenna_sku", "approvals_required", "approvals_held", "local_rep",
            "label_language", "environmental_registrations", "battery_transport",
            "tax_importer", "sanctions_export", "evidence", "owner", "blockers",
        )
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "compliance").mkdir()
            (root / "compliance/evidence.md").write_text(
                "revision-specific evidence\n"
            )
            (root / "manifest.json").write_text(json.dumps({
                "sale_allowed": True,
                "sale_markets": ["US"],
                "sale_radio": {"initial_profile": "us-profile"},
            }))
            (root / "RELEASE-GATES.md").write_text(
                "# Gates\n\n- [x] all engineering, compliance, and commercial gates\n"
            )
            row = {
                "country": "US",
                "status": "sale-enabled",
                "radio_band": "US915",
                "firmware_profile": "us-profile",
                "module_sku": "approved-module",
                "antenna_sku": "approved-antenna",
                "approvals_required": "FCC",
                "approvals_held": "FCC",
                "local_rep": "manufacturer",
                "label_language": "en",
                "environmental_registrations": "complete",
                "battery_transport": "UN38.3",
                "tax_importer": "manufacturer",
                "sanctions_export": "screened",
                "evidence": "evidence.md",
                "owner": "release-owner",
                "blockers": "",
            }
            with (root / "compliance/MARKET-MATRIX.csv").open(
                "w", newline="", encoding="utf-8"
            ) as stream:
                writer = csv.DictWriter(stream, fieldnames=required)
                writer.writeheader()
                writer.writerow(row)
            self.assertEqual(check_fulfillment(root, "US"), [])


if __name__ == "__main__":
    unittest.main()
