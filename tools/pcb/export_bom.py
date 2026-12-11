#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Validate the controlled Ocean BOM against the PCB and export assembly data."""

import argparse
import csv
import io
from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BOARD = ROOT / "hardware/release/electrical/ecocell-ocean.kicad_pcb"
DEFAULT_SOURCE = ROOT / "hardware/release/electrical/ecocell-ocean-bom.csv"
DEFAULT_OUTPUT = ROOT / "hardware/release/electrical/fab/ecocell-ocean-bom.csv"
OUTPUT_FIELDS = [
    "Qty",
    "References",
    "Value",
    "Footprint",
    "Manufacturer",
    "MPN",
    "Alternate",
    "Layer",
    "Assembly",
    "Status",
    "Notes",
]


def ref_key(ref):
    digits = "".join(char for char in ref if char.isdigit())
    return ref[:1], int(digits) if digits else 0, ref


def read_controlled_bom(path):
    text = "\n".join(
        line for line in path.read_text(encoding="utf-8").splitlines()
        if not line.lstrip().startswith("#")
    )
    return list(csv.DictReader(io.StringIO(text)))


def is_excluded(footprint):
    ref = str(footprint.GetReference())
    attrs = footprint.GetAttributes()
    return (
        ref == "REF**"
        or ref.startswith(("FID", "H"))
        or bool(attrs & pcbnew.FP_EXCLUDE_FROM_BOM)
    )


def build_bom(board, source_path):
    board_items = {
        str(fp.GetReference()): fp
        for fp in board.GetFootprints()
        if not is_excluded(fp)
    }

    rows = read_controlled_bom(source_path)
    part_refs = {}
    offboard_refs = set()
    holds = []
    output_rows = []
    for row in rows:
        refs = [ref.strip() for ref in row["References"].split(",") if ref.strip()]
        qty = int(row["Qty"])
        if len(refs) != qty:
            raise ValueError(
                f"{row['References']}: declared quantity {qty}, found {len(refs)} references"
            )
        required = ("Value", "Footprint", "Manufacturer", "MPN", "Assembly", "Status")
        missing = [field for field in required if not row.get(field, "").strip()]
        if missing:
            raise ValueError(f"{row['References']}: missing required fields: {', '.join(missing)}")
        for ref in refs:
            if ref in part_refs:
                raise ValueError(f"{ref}: appears in multiple controlled BOM rows")
            part_refs[ref] = row

        if row["Status"].strip().upper() == "HOLD":
            holds.append(f"{row['References']}: {row['Notes']}")

        if row["Assembly"].strip().upper() == "OFFBOARD":
            offboard_refs.update(refs)
            if any(ref in board_items for ref in refs):
                raise ValueError(f"{row['References']}: off-board item also exists on the PCB")
            side = "off-board"
        else:
            missing_refs = [ref for ref in refs if ref not in board_items]
            if missing_refs:
                raise ValueError(f"controlled BOM references missing from PCB: {', '.join(missing_refs)}")
            sides = set()
            for ref in refs:
                fp = board_items[ref]
                value = str(fp.GetValue())
                footprint = str(fp.GetFPID().GetLibItemName())
                if value != row["Value"]:
                    raise ValueError(f"{ref}: BOM value {row['Value']!r} != PCB value {value!r}")
                if footprint != row["Footprint"]:
                    raise ValueError(
                        f"{ref}: BOM footprint {row['Footprint']!r} != PCB footprint {footprint!r}"
                    )
                attrs = fp.GetAttributes()
                smd = bool(attrs & pcbnew.FP_SMD) and not bool(
                    attrs & pcbnew.FP_THROUGH_HOLE
                )
                expected_assembly = "SMT" if smd else "THT"
                if row["Assembly"].strip().upper() != expected_assembly:
                    raise ValueError(
                        f"{ref}: BOM assembly {row['Assembly']!r} != PCB footprint type {expected_assembly}"
                    )
                sides.add("bottom" if fp.IsFlipped() else "top")
            if len(sides) != 1:
                raise ValueError(f"{row['References']}: one BOM line spans multiple board sides")
            side = sides.pop()

        output_rows.append(
            {
                "Qty": qty,
                "References": ",".join(sorted(refs, key=ref_key)),
                "Value": row["Value"],
                "Footprint": row["Footprint"],
                "Manufacturer": row["Manufacturer"],
                "MPN": row["MPN"],
                "Alternate": row.get("Alternate", ""),
                "Layer": side,
                "Assembly": row["Assembly"].strip().upper(),
                "Status": row["Status"].strip().upper(),
                "Notes": row.get("Notes", ""),
            }
        )

    expected = set(board_items)
    supplied = {ref for ref in part_refs if ref not in offboard_refs}
    missing = sorted(expected - supplied, key=ref_key)
    extra = sorted(supplied - expected, key=ref_key)
    if missing or extra:
        raise ValueError(
            "controlled BOM coverage mismatch; "
            f"missing={','.join(missing) or '-'} extra={','.join(extra) or '-'}"
        )

    output_rows.sort(
        key=lambda row: (row["Layer"] == "off-board", ref_key(row["References"].split(",")[0]))
    )
    return output_rows, holds, len(supplied)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=Path, default=DEFAULT_BOARD)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    board = pcbnew.LoadBoard(str(args.board))
    output_rows, holds, part_count = build_bom(board, args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(output_rows)

    print(
        f"BOM: {len(output_rows)} lines, {part_count} PCB parts, "
        f"{len(holds)} production holds -> {args.output}"
    )
    for hold in holds:
        print(f"HOLD: {hold}")


if __name__ == "__main__":
    main()
