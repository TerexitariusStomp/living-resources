# SPDX-License-Identifier: AGPL-3.0-or-later
"""Import a completed v3 SES into a copy of the hardened candidate.

Usage: import_v3_ses.py input.kicad_pcb route.ses output.kicad_pcb
The output should live beside the matching .kicad_pro and .kicad_sch for DRC.
"""

import os
import sys

import pcbnew

from route_v3 import (
    REF_FIXES,
    check_power_track_widths,
    configure_routing_netclasses,
)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__.strip())
    source, ses, output = map(os.path.abspath, sys.argv[1:])
    board = pcbnew.LoadBoard(source)
    configure_routing_netclasses(board)
    if not pcbnew.ImportSpecctraSES(board, ses):
        sys.exit("SES import failed")
    try:
        check_power_track_widths(board)
    except ValueError as exc:
        sys.exit(str(exc))

    for drawing in board.GetDrawings():
        if (isinstance(drawing, pcbnew.PCB_TEXT)
                and "KEEPOUT" in drawing.GetText()):
            drawing.SetLayer(pcbnew.Cmts_User)
    for ref, (position, angle) in REF_FIXES.items():
        footprint = board.FindFootprintByReference(ref)
        if footprint is None:
            print(f"warning: missing footprint {ref}; skipping silk fix")
            continue
        reference = footprint.Reference()
        reference.SetPosition(pcbnew.VECTOR2I_MM(*position))
        if angle is not None:
            reference.SetTextAngleDegrees(angle)

    gnd = board.FindNet("GND")
    if gnd is None:
        sys.exit("board has no GND net")
    existing_layers = {
        zone.GetLayer()
        for zone in board.Zones()
        if not zone.GetIsRuleArea() and zone.GetNetCode() == gnd.GetNetCode()
    }
    # Reuse existing GND pours when continuing a route. Removing zones and
    # rebuilding them in one pcbnew session can invalidate SWIG shape handles.
    x0, y0, x1, y1 = 0.3, 0.3, 109.7, 79.7
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        if layer in existing_layers:
            continue
        zone = pcbnew.ZONE(board)
        zone.SetNet(gnd)
        zone.SetLayer(layer)
        zone.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        zone.SetThermalReliefGap(pcbnew.FromMM(0.25))
        zone.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.2))
        zone.SetMinThickness(pcbnew.FromMM(0.25))
        zone.SetLocalClearance(pcbnew.FromMM(0.3))
        zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        zone.SetMinIslandArea(pcbnew.FromMM(2.0))
        outline = zone.Outline()
        outline.NewOutline()
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            outline.Append(pcbnew.VECTOR2I_MM(x, y))
        board.Add(zone)

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(output, board)
    print(f"saved {output}; tracks={len(list(board.GetTracks()))}, "
          f"zones={len(list(board.Zones()))}")


if __name__ == "__main__":
    main()
