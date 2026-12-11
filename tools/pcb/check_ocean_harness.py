#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check documented Ocean connector pinouts and families against the PCB."""

import re
from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parents[2]
BOARD = ROOT / "hardware/release/electrical/ecocell-ocean.kicad_pcb"
HARNESS = ROOT / "hardware/release/HARNESS.md"
ROW = re.compile(r"^\|\s*(J_[A-Z0-9_]+)\s*\|\s*([^|]+)\|\s*([^|]+)\|", re.MULTILINE)


def connector_type_matches(ref, footprint, documented, pad_count):
    item = str(footprint.GetFPID().GetLibItemName())
    kind = documented.strip().lower().replace("×", "x")
    if ref == "J_SD":
        return "microsd socket" in kind
    if item.startswith("JST_XH_"):
        return kind == f"jst xh-{pad_count}"
    match = re.match(r"PinHeader_1x(\d+)_P2\.54mm", item)
    if match:
        return kind == f"1x{int(match.group(1))} hdr 2.54"
    return False


def parse_pad_map(ref, text):
    result = {}
    for field in text.split("·"):
        pieces = field.strip().split()
        if len(pieces) != 2:
            raise ValueError(f"{ref}: malformed pin field {field!r}")
        pad, net = pieces
        if pad in result:
            if result[pad] != net:
                raise ValueError(f"{ref}: conflicting documented net for pad {pad}")
        result[pad] = net
    return result


def main():
    board = pcbnew.LoadBoard(str(BOARD))
    footprints = {
        str(fp.GetReference()): fp
        for fp in board.GetFootprints()
        if str(fp.GetReference()).startswith("J_")
    }
    text = HARNESS.read_text(encoding="utf-8")
    documented = {}
    for ref, connector_type, pin_text in ROW.findall(text):
        if ref in documented:
            raise ValueError(f"{ref}: duplicate connector row in harness")
        documented[ref] = (
            connector_type.strip(),
            parse_pad_map(ref, pin_text.strip()),
        )

    if set(footprints) != set(documented):
        raise ValueError(
            "harness connector coverage differs from PCB; "
            f"missing={sorted(set(footprints) - set(documented))}, "
            f"extra={sorted(set(documented) - set(footprints))}"
        )

    for ref, footprint in footprints.items():
        connector_type, pin_map = documented[ref]
        expected = {}
        for pad in footprint.Pads():
            name = str(pad.GetPadName())
            net = str(pad.GetNetname())
            if net:
                expected[name] = net
        if pin_map != expected:
            raise ValueError(
                f"{ref}: harness pad/net map differs; "
                f"expected={expected}, documented={pin_map}"
            )
        if not connector_type_matches(ref, footprint, connector_type, len(expected)):
            raise ValueError(
                f"{ref}: connector family {connector_type!r} does not match "
                f"PCB footprint {str(footprint.GetFPID().GetLibItemName())!r}"
            )

    print(f"PASS: {len(footprints)} connector families and pad/net maps match the PCB")


if __name__ == "__main__":
    main()
