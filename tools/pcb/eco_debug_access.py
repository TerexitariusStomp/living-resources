#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Add reference programming-access test pads to the Ocean R0 PCB.

Adds TP_EN near the ESP32-S3 EN pin and TP_BOOT near module pad 27/GPIO0,
assigns the previously netless GPIO0 pad to IO0, and routes short copper
connections.  This improves service fixture access only; it is not production
approval or a validated programming fixture.

usage: eco_debug_access.py input.kicad_pcb [output.kicad_pcb]
"""

import argparse
import os
import sys
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eco_tp4056_ce as eco
from eco_tp4056_temp import EcoError, connected, pad, refill_and_save, route_pad_to_net


FPLIBS = "/usr/share/kicad/footprints"
TP_POSITIONS = {
    "TP_EN": ((21.5, 23.0), "EN"),
    "TP_BOOT": ((44.5, 36.25), "IO0"),
}


def net(board, name):
    found = board.FindNet(name)
    if found is not None:
        return found
    found = pcbnew.NETINFO_ITEM(board, name)
    board.Add(found)
    try:
        board.BuildListOfNets()
    except Exception:
        pass
    return board.FindNet(name) or found


def footprint(board, reference):
    for fp in board.GetFootprints():
        if str(fp.GetReference()) == reference:
            return fp
    return None


def add_testpoint(board, reference, position, net_name):
    fp = footprint(board, reference)
    if fp is not None:
        return False
    fp = pcbnew.FootprintLoad(
        os.path.join(FPLIBS, "TestPoint.pretty"), "TestPoint_Pad_1.0x1.0mm"
    )
    if fp is None:
        raise EcoError("cannot load 1.0 mm testpoint footprint")
    fp.SetReference(reference)
    fp.SetValue(reference)
    fp.SetPosition(pcbnew.VECTOR2I(round(position[0] * 1e6), round(position[1] * 1e6)))
    board.Add(fp)
    tp_net = net(board, net_name)
    for candidate in fp.Pads():
        candidate.SetNet(tp_net)
    try:
        fp.Reference().SetVisible(False)
    except Exception:
        pass
    return True


def apply_eco(input_path, output_path):
    board = pcbnew.LoadBoard(str(input_path))
    boot_pad = pad(board, "U_MCU", "27")
    if str(boot_pad.GetNetname()) not in {"", "IO0"}:
        raise EcoError(f"U_MCU.27 unexpectedly uses net {boot_pad.GetNetname()!r}")
    if str(boot_pad.GetNetname()) != "IO0":
        boot_pad.SetNet(net(board, "IO0"))

    added = [
        ref for ref, (position, net_name) in TP_POSITIONS.items()
        if add_testpoint(board, ref, position, net_name)
    ]
    try:
        board.BuildListOfNets()
    except Exception:
        pass

    results = []
    for ref, target_pad, net_name, bounds in (
        ("TP_EN", ("U_MCU", "3"), "EN", (17.0, 20.0, 29.0, 31.0)),
        ("TP_BOOT", ("U_MCU", "27"), "IO0", (37.0, 35.0, 47.0, 45.0)),
    ):
        tp_pad = pad(board, ref, "1")
        target = pad(board, *target_pad)
        target_net = net(board, net_name)
        if not connected(board, tp_pad, target):
            results.append((f"{ref}-{net_name}",) + route_pad_to_net(
                board, tp_pad, target_net, bounds, local=True,
            ))
        else:
            results.append((f"{ref}-{net_name}", 0, 0, []))

    refill_and_save(board, output_path)
    if added:
        print("added testpoints:", ",".join(added))
    else:
        print("testpoints already present")
    for name, segments, vias, geometry in results:
        print(f"{name}: {segments} track segment(s), {vias} via(s)")
        if geometry:
            print("path:", " -> ".join(
                f"({x:.2f},{y:.2f},{board.GetLayerName(layer)})"
                for x, y, layer in geometry
            ))
    print(f"saved: {output_path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        apply_eco(args.input, args.output or args.input)
    except EcoError as error:
        raise SystemExit(f"FAIL: {error}")


if __name__ == "__main__":
    main()
