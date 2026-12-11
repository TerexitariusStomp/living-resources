#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fail-closed, read-only check before a v3 unit is offered or shipped."""

import argparse
import csv
import json
import sys
from pathlib import Path

try:
    from .check_market_matrix import check as check_market_matrix
except ImportError:
    from check_market_matrix import check as check_market_matrix


ROOT = Path(__file__).resolve().parents[2] / "hardware/release/v3"
MARKET_MATRIX = Path("compliance/MARKET-MATRIX.csv")
MANIFEST = Path("manifest.json")
GATES = Path("RELEASE-GATES.md")
SALE_STATUSES = {"sale-enabled"}


def _read_market(path: Path, country: str) -> dict[str, str] | None:
    with path.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            if row.get("country", "").strip().upper() == country.upper():
                return row
    return None


def _open_gates(path: Path) -> list[str]:
    open_items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("- [ ] "):
            open_items.append(stripped[6:])
    return open_items


def check_fulfillment(root: Path, country: str) -> list[str]:
    """Return blockers; this function never authorizes an order by itself."""
    errors: list[str] = []
    manifest_path = root / MANIFEST
    matrix_path = root / MARKET_MATRIX
    gates_path = root / GATES

    for path in (manifest_path, matrix_path, gates_path):
        if not path.is_file():
            errors.append(f"missing release control: {path.relative_to(root)}")
    if errors:
        return errors

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"invalid release manifest: {error}"]

    if not manifest.get("sale_allowed", False):
        errors.append("release manifest does not permit sale")
    markets = manifest.get("sale_markets")
    if not isinstance(markets, list) or country.upper() not in {
        str(item).upper() for item in markets
    }:
        errors.append(f"{country.upper()} is not listed in sale_markets")

    market = _read_market(matrix_path, country)
    if market is None:
        errors.append(f"{country.upper()} has no market-matrix row")
    else:
        if market.get("status", "").strip().lower() not in SALE_STATUSES:
            errors.append(
                f"{country.upper()} market status is "
                f"{market.get('status', '').strip() or 'missing'}, not sale-enabled"
            )
        blockers = market.get("blockers", "").strip()
        if blockers:
            errors.append(f"{country.upper()} market row has blockers: {blockers}")
        if check_market_matrix(matrix_path):
            errors.append("market-matrix launch evidence is incomplete")
        evidence_items = [
            item.strip()
            for item in market.get("evidence", "").split(";")
            if item.strip()
        ]
        for item in evidence_items:
            evidence_path = Path(item)
            if not evidence_path.is_absolute():
                if evidence_path.parts[:1] == ("compliance",):
                    evidence_path = root / evidence_path
                else:
                    evidence_path = root / "compliance" / evidence_path
            if not evidence_path.is_file():
                errors.append(f"{country.upper()} evidence file is missing: {item}")
        profile = manifest.get("sale_radio", {}).get("initial_profile")
        if not profile:
            errors.append("release manifest has no approved sale radio profile")
        elif market.get("firmware_profile", "").strip() != profile:
            errors.append("market firmware profile does not match release manifest")

    open_items = _open_gates(gates_path)
    if open_items:
        errors.append(f"{len(open_items)} release gate(s) remain unchecked")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="v3 release directory")
    parser.add_argument("--country", required=True, help="ISO country code")
    args = parser.parse_args()

    errors = check_fulfillment(args.root, args.country.strip().upper())
    if errors:
        for error in errors:
            print(f"FULFILLMENT BLOCKED: {error}", file=sys.stderr)
        return 1
    print(
        f"Preflight passed for {args.country.strip().upper()}. "
        "This is a repository check, not legal or commercial approval."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
