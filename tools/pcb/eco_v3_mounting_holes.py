#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Add verified v3 PCBA mounting holes and relocate the lower fiducials.

The v3 mechanical package assumed a four-hole board pattern, but the released
PCB had no mounting holes at all.  This ECO adds four non-plated M2.5 holes in
copper-free locations and moves FID1/FID2 far enough inward that the corner
holes do not overlap the fiducial/mask openings.  The hole pattern is
intentionally not the historic rectangular assumption: J9/J10, J1, and other
edge connectors occupy the corners, so the verified pattern is trapezoidal.

usage: eco_v3_mounting_holes.py input.kicad_pcb [output.kicad_pcb]
"""

import argparse
import math
import os
import sys
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eco_tp4056_temp import EcoError, refill_and_save

FPLIBS = "/usr/share/kicad/footprints"

# Board coordinates in millimetres, KiCad board origin.  The bottom pair is
# inset 4 mm from the board edges.  The top pair is constrained by the U.FL
# antenna connectors/modules and uses the verified copper-free top-edge areas.
MOUNTING_HOLES = {
    "H1": (40.0, 4.0),
    "H2": (80.0, 4.0),
    "H3": (4.0, 76.0),
    "H4": (106.0, 76.0),
}
FIDUCIAL_MOVES = {
    "FID1": (10.0, 76.0),
    "FID2": (100.0, 76.0),
}
HOLE_RADIUS = 1.35
# Minimum copper-edge clearance outside the drilled hole.  This is a layout
# review floor for this ECO, not a substitute for fabricator review.
MIN_COPPER_CLEARANCE = 1.2


def mm(value):
    return round(value * 1e6)


def footprint(board, reference):
    for fp in board.GetFootprints():
        if str(fp.GetReference()) == reference:
            return fp
    return None


def move_fiducials(board):
    moved = []
    for reference, (x, y) in FIDUCIAL_MOVES.items():
        fp = footprint(board, reference)
        if fp is None:
            raise EcoError(f"{reference} missing; refusing ambiguous mounting ECO")
        current = (pcbnew.ToMM(fp.GetPosition().x), pcbnew.ToMM(fp.GetPosition().y))
        if (round(current[0], 3), round(current[1], 3)) != (x, y):
            fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
            moved.append(f"{reference} {current[0]:.3f},{current[1]:.3f} -> {x:.3f},{y:.3f}")
    return moved


def add_mounting_hole(board, reference, x, y):
    fp = footprint(board, reference)
    if fp is not None:
        fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        fp.SetValue("M2.5 NPTH")
        fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.7mm"))
        return False
    fp = pcbnew.FootprintLoad(
        os.path.join(FPLIBS, "MountingHole.pretty"), "MountingHole_2.7mm"
    )
    if fp is None:
        raise EcoError("cannot load MountingHole_2.7mm footprint")
    fp.SetReference(reference)
    fp.SetValue("M2.5 NPTH")
    fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.7mm"))
    fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    try:
        fp.Reference().SetVisible(False)
    except Exception:
        pass
    board.Add(fp)
    return True


def point_segment_distance(px, py, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def copper_clearance(board, x, y):
    """Return conservative clearance from the hole edge to pad/track copper."""
    worst = (float("inf"), "no copper")
    for fp in board.GetFootprints():
        reference = str(fp.GetReference())
        if reference in MOUNTING_HOLES:
            continue
        for candidate in fp.Pads():
            pos = candidate.GetPosition()
            size = candidate.GetSize()
            radius = max(pcbnew.ToMM(size.x), pcbnew.ToMM(size.y)) / 2.0
            distance = math.hypot(
                pcbnew.ToMM(pos.x) - x, pcbnew.ToMM(pos.y) - y
            ) - radius - HOLE_RADIUS
            if distance < worst[0]:
                worst = (distance, f"pad {reference}.{candidate.GetNumber()}")
    for track in board.GetTracks():
        if track.Type() != pcbnew.PCB_TRACE_T:
            continue
        start = track.GetStart()
        end = track.GetEnd()
        distance = point_segment_distance(
            x,
            y,
            pcbnew.ToMM(start.x),
            pcbnew.ToMM(start.y),
            pcbnew.ToMM(end.x),
            pcbnew.ToMM(end.y),
        ) - pcbnew.ToMM(track.GetWidth()) / 2.0 - HOLE_RADIUS
        if distance < worst[0]:
            worst = (distance, "track")
    return worst


def validate_hole_positions(board):
    report = []
    for reference, (x, y) in MOUNTING_HOLES.items():
        if not (HOLE_RADIUS + 1.5 <= x <= 110.0 - HOLE_RADIUS - 1.5):
            raise EcoError(f"{reference} has insufficient board-edge ligament")
        if not (HOLE_RADIUS + 1.5 <= y <= 80.0 - HOLE_RADIUS - 1.5):
            raise EcoError(f"{reference} has insufficient board-edge ligament")
        clearance, nearest = copper_clearance(board, x, y)
        report.append((reference, x, y, clearance, nearest))
        if clearance < MIN_COPPER_CLEARANCE:
            raise EcoError(
                f"{reference} copper clearance {clearance:.2f} mm to {nearest} "
                f"is below {MIN_COPPER_CLEARANCE:.2f} mm"
            )
    return report


def apply_eco(input_path, output_path):
    board = pcbnew.LoadBoard(str(input_path))
    moved = move_fiducials(board)
    added = [
        reference
        for reference, (x, y) in MOUNTING_HOLES.items()
        if add_mounting_hole(board, reference, x, y)
    ]
    report = validate_hole_positions(board)
    refill_and_save(board, output_path)
    for line in moved:
        print("moved fiducial:", line)
    if not moved:
        print("fiducials already at ECO positions")
    print("added mounting holes:", ",".join(added) if added else "already present")
    for reference, x, y, clearance, nearest in report:
        print(
            f"{reference}: ({x:.3f},{y:.3f}) copper-edge clearance "
            f"{clearance:.2f} mm to {nearest}"
        )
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
