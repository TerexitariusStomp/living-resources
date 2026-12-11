#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Apply the TP4056 pack-temperature/input safety ECO to the Ocean PCB.

This is a reference prototype ECO, not production approval.  It replaces the
two-wire battery connector with a three-wire XH connector, adds the TP4056
TEMP pull-up/divider topology, lowers the programmed charge current, and
routes the new copper with the fixed-copper-aware router used by the CE ECO.

usage: eco_tp4056_temp.py input.kicad_pcb [output.kicad_pcb]
"""

import argparse
import os
import sys
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eco_tp4056_ce as eco


FPLIBS = "/usr/share/kicad/footprints"
R_NTCU_POS = (62.5, 48.75)


class EcoError(RuntimeError):
    pass


def footprint(board, reference):
    for item in board.GetFootprints():
        if str(item.GetReference()) == reference:
            return item
    raise EcoError(f"missing footprint {reference}")


def pad(board, reference, number):
    return eco.find_pad(board, reference, number)


def set_pad_net(board, pad_obj, net_name):
    net = board.FindNet(net_name)
    if net is None:
        raise EcoError(f"missing net {net_name}")
    pad_obj.SetNet(net)
    return net


def connected(board, first, second):
    connectivity = board.GetConnectivity()
    first_items = {
        item.m_Uuid.AsString()
        for item in connectivity.GetConnectedItems(first)
    }
    return second.m_Uuid.AsString() in first_items


def net_goal_cells(board, netcode, seed_pad, local_center=None, wide=False):
    goals = {}
    cx = cy = None
    if local_center is not None:
        cx, cy = local_center
    xspan = 25 if not wide else 120
    yspan = 20 if not wide else 90
    seed_uuid = seed_pad.m_Uuid.AsString()

    def include_pos(item):
        if cx is None:
            return True
        pos = item.GetPosition()
        x, y = pos.x / 1e6, pos.y / 1e6
        return abs(x - cx) <= xspan and abs(y - cy) <= yspan

    for item in list(board.GetTracks()):
        if item.GetNetCode() == netcode and include_pos(item):
            for ix, iy, layer, anchor in eco.TargetedRouter.cells_of_item(item):
                goals.setdefault((ix, iy, layer), anchor)
    for fp in board.GetFootprints():
        for candidate in fp.Pads():
            if candidate.GetNetCode() != netcode:
                continue
            if candidate.m_Uuid.AsString() == seed_uuid:
                continue
            if not include_pos(candidate):
                continue
            for ix, iy, layer, anchor in eco.TargetedRouter.cells_of_item(candidate):
                goals.setdefault((ix, iy, layer), anchor)
    return goals


def seed_for_pad(pad_obj):
    x, y = eco.mm(pad_obj.GetPosition())
    layers = set(pad_obj.GetLayerSet().Seq())
    if pcbnew.F_Cu in layers:
        layer = pcbnew.F_Cu
    elif pcbnew.B_Cu in layers:
        layer = pcbnew.B_Cu
    else:
        layer = next(iter(layers))
    return {(round(x / eco.GS), round(y / eco.GS), layer): (x, y)}


def route_pad_to_net(board, pad_obj, net, bounds, wide=False, local=True):
    netcode = net.GetNetCode()
    center = eco.mm(pad_obj.GetPosition())
    seeds = seed_for_pad(pad_obj)
    goals = net_goal_cells(
        board, netcode, pad_obj,
        local_center=center if local else None,
        wide=wide,
    )
    for state in seeds:
        goals.pop(state, None)
    if not goals:
        raise EcoError(f"no target copper on {net.GetNetname()} for routed pad")

    # Keep reference-ECO signal copper on the outer layers.  All four layers
    # still participate in collision checks.
    eco.ROUTE_LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]
    router = eco.TargetedRouter(board, netcode)
    path = router.astar(seeds, goals, bounds)
    if not path:
        raise EcoError(
            f"no DRC-clear route from pad at {center} to {net.GetNetname()}"
        )
    segments, vias, geometry = router.emit_path(path, seeds, goals)
    return segments, vias, geometry


def replace_battery_connector(board):
    fp = footprint(board, "J_BAT")
    item_name = str(fp.GetFPID().GetLibItemName())
    pos = fp.GetPosition()
    orientation = fp.GetOrientationDegrees()
    if "B3B-XH-A" in item_name:
        return False

    if "B2B-XH-A" not in item_name:
        raise EcoError(f"unexpected J_BAT footprint {item_name}")
    board.Delete(fp)

    new_fp = pcbnew.FootprintLoad(
        os.path.join(FPLIBS, "Connector_JST.pretty"),
        "JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical",
    )
    if new_fp is None:
        raise EcoError("cannot load JST XH 3-pin footprint")
    new_fp.SetReference("J_BAT")
    new_fp.SetValue("BAT")
    # Shift 1 mm toward J_PWR so the wider 3-pin courtyard clears J_EMIT.
    # The power pins are then reconnected by short copper routes.
    new_fp.SetPosition(pcbnew.VECTOR2I(pos.x - 1_000_000, pos.y))
    new_fp.SetOrientationDegrees(orientation)
    board.Add(new_fp)
    set_pad_net(board, eco.find_pad(board, "J_BAT", "1"), "VBAT")
    gnd_pad = eco.find_pad(board, "J_BAT", "2")
    set_pad_net(board, gnd_pad, "GND")
    # High-current battery return: use a solid plane connection.  Thermal
    # relief at this congested connector position otherwise starves to one
    # spoke after the wider three-pin footprint is introduced.
    gnd_pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    set_pad_net(board, eco.find_pad(board, "J_BAT", "3"), "NTC")
    return True


def add_ntc_pullup(board):
    existing = next(
        (fp for fp in board.GetFootprints() if str(fp.GetReference()) == "R_NTCU"),
        None,
    )
    if existing is not None:
        return False
    fp = pcbnew.FootprintLoad(
        os.path.join(FPLIBS, "Resistor_SMD.pretty"), "R_0603_1608Metric"
    )
    if fp is None:
        raise EcoError("cannot load 0603 resistor footprint")
    fp.SetReference("R_NTCU")
    fp.SetValue("4.75k")
    fp.SetPosition(pcbnew.VECTOR2I(
        round(R_NTCU_POS[0] * 1e6), round(R_NTCU_POS[1] * 1e6)
    ))
    board.Add(fp)
    try:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    except TypeError:
        fp.Flip(fp.GetPosition())
    set_pad_net(board, eco.find_pad(board, "R_NTCU", "1"), "VIN")
    set_pad_net(board, eco.find_pad(board, "R_NTCU", "2"), "NTC")
    return True


def refill_and_save(board, output_path):
    filler = pcbnew.ZONE_FILLER(board)
    zones = [zone for zone in board.Zones() if not zone.GetIsRuleArea()]
    filler.Fill(zones)
    pcbnew.SaveBoard(str(output_path), board)


def apply_eco(input_path, output_path):
    board = pcbnew.LoadBoard(str(input_path))
    ntc_net = board.FindNet("NTC")
    vin_net = board.FindNet("VIN")
    if ntc_net is None or vin_net is None:
        raise EcoError("required NTC/VIN net missing")

    changed = []
    r_ntc = footprint(board, "R_NTC")
    r_prog = footprint(board, "R_PROG")
    if str(r_ntc.GetValue()) != "44.2k":
        r_ntc.SetValue("44.2k")
        changed.append("R_NTC value 10k -> 44.2k")
    if str(r_prog.GetValue()) != "5.6k":
        r_prog.SetValue("5.6k")
        changed.append("R_PROG value 1.2k -> 5.6k")

    if replace_battery_connector(board):
        changed.append("J_BAT 2-pin XH -> 3-pin XH with pin 3 as pack NTC")
    if add_ntc_pullup(board):
        changed.append("added R_NTCU 4.75k TEMP pull-up")

    # Keep the battery return solid whether this run replaced the connector
    # or the script is re-applied to an already corrected board.
    try:
        pad(board, "J_BAT", "2").SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    except EcoError:
        pass

    try:
        board.BuildListOfNets()
    except Exception:
        pass

    # Connect the added divider pull-up first, then the long pack-NTC input.
    ntcu_up = pad(board, "R_NTCU", "1")
    ntcu_node = pad(board, "R_NTCU", "2")
    vcc_pad = pad(board, "U_CHG", "4")
    temp_pad = pad(board, "U_CHG", "1")
    results = []

    if not connected(board, ntcu_up, vcc_pad):
        results.append(("R_NTCU.1-VIN",) + route_pad_to_net(
            board, ntcu_up, vin_net,
            (52.0, 34.0, 78.0, 54.0),
        ))
    else:
        results.append(("R_NTCU.1-VIN", 0, 0, []))

    if not connected(board, ntcu_node, temp_pad):
        results.append(("R_NTCU.2-NTC",) + route_pad_to_net(
            board, ntcu_node, ntc_net,
            (52.0, 34.0, 78.0, 54.0),
        ))
    else:
        results.append(("R_NTCU.2-NTC", 0, 0, []))

    for pin, net_name, target in (
        ("1", "VBAT", "5"),
        ("2", "GND", "3"),
    ):
        power_pad = pad(board, "J_BAT", pin)
        power_net = board.FindNet(net_name)
        if power_net is None:
            raise EcoError(f"missing net {net_name}")
        if not connected(board, power_pad, pad(board, "U_CHG", target)):
            results.append((f"J_BAT.{pin}-{net_name}",) + route_pad_to_net(
                board, power_pad, power_net,
                (24.0, 68.0, 50.0, 88.0), wide=True, local=True,
            ))
        else:
            results.append((f"J_BAT.{pin}-{net_name}", 0, 0, []))

    bat_ntc = pad(board, "J_BAT", "3")
    if not connected(board, bat_ntc, temp_pad):
        # First try a bounded route across the lower half; if that fails,
        # broaden it rather than inventing a schematic-only connection.
        try:
            route = route_pad_to_net(
                board, bat_ntc, ntc_net,
                (35.0, 35.0, 104.0, 84.0), wide=True, local=False,
            )
        except EcoError:
            route = route_pad_to_net(
                board, bat_ntc, ntc_net,
                (1.0, 1.0, 119.0, 89.0), wide=True, local=False,
            )
        results.append(("J_BAT.3-NTC",) + route)
    else:
        results.append(("J_BAT.3-NTC", 0, 0, []))

    refill_and_save(board, output_path)
    for change in changed:
        print(change)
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
    output = args.output or args.input
    try:
        apply_eco(args.input, output)
    except EcoError as error:
        raise SystemExit(f"FAIL: {error}")


if __name__ == "__main__":
    main()
