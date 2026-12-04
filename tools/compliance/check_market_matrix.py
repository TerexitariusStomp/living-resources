# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fail unless every sale-enabled market row has complete launch evidence."""

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = {
    "country", "status", "radio_band", "firmware_profile", "module_sku",
    "antenna_sku", "approvals_required", "approvals_held", "local_rep",
    "label_language", "environmental_registrations", "battery_transport",
    "tax_importer", "sanctions_export", "evidence", "owner",
}
SALE_STATUSES = {"sale-enabled", "pilot-sale"}


def check(path: Path) -> list[str]:
    errors: list[str] = []
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    missing = REQUIRED - set(rows[0].keys() if rows else [])
    if missing:
        errors.append(f"missing columns: {sorted(missing)}")
    for n, row in enumerate(rows, 2):
        if row["status"] in SALE_STATUSES:
            for col in REQUIRED:
                if not row.get(col) or row[col].lower() in {"tbd", "unassigned", "none", "none yet"}:
                    errors.append(f"{row['country']} line {n}: {col} incomplete")
            if "pending" in row.get("blockers", "").lower():
                errors.append(f"{row['country']} line {n}: pending blocker")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("matrix", type=Path)
    args = ap.parse_args()
    errors = check(args.matrix)
    for error in errors:
        print(f"market-matrix: {error}", file=sys.stderr)
    if errors:
        return 1
    print("market-matrix: all sale-enabled rows complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
