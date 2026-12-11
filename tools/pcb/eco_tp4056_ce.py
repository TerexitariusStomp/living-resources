#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Apply the TP4056 charge-enable copper ECO to the authoritative Ocean PCB.

The released layout incorrectly escaped U_CHG.8 (TP4056 CE) into the GND
pour.  This tool removes only that local escape, changes the pad to VIN,
and routes a replacement connection with an exact-shape, fixed-copper-aware
A* search on the outer layers.  Zones are not treated as blockers because
they are refilled after routing and clear around the new copper.

usage: eco_tp4056_ce.py input.kicad_pcb [output.kicad_pcb]
"""

import argparse
import collections
import heapq
import math
import sys
from pathlib import Path

import pcbnew


GS = 0.15
TRACK_WIDTH = 0.20
CLEARANCE = 0.20
TRACK_MARGIN = TRACK_WIDTH / 2 + CLEARANCE + 0.02
VIA_DIAMETER = 0.6
VIA_DRILL = 0.3
VIA_MARGIN = VIA_DIAMETER / 2 + CLEARANCE + 0.02
COPPER_LAYERS = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
ROUTE_LAYERS = COPPER_LAYERS
BUCKET = 1.0
EPS = 0.025


def mm(point):
    return point.x / 1e6, point.y / 1e6


def key(point):
    return round(point[0] / EPS), round(point[1] / EPS)


class EcoError(RuntimeError):
    pass


class TargetedRouter:
    def __init__(self, board, netcode):
        self.board = board
        self.netcode = netcode
        self.items = {
            layer: collections.defaultdict(list) for layer in COPPER_LAYERS
        }
        self.vias = collections.defaultdict(list)
        self.keep_cells = set()
        self.edge_bbox = board.GetBoardEdgesBoundingBox()
        self._collect_keepouts()
        self._collect_copper()

    def _collect_keepouts(self):
        keep_zones = []
        for zone in list(self.board.Zones()):
            if zone.GetIsRuleArea() and (
                zone.GetDoNotAllowTracks() or zone.GetDoNotAllowVias()
            ):
                keep_zones.append(zone)
        for footprint in self.board.GetFootprints():
            for zone in footprint.Zones():
                if zone.GetIsRuleArea() and (
                    zone.GetDoNotAllowTracks() or zone.GetDoNotAllowVias()
                ):
                    keep_zones.append(zone)

        for zone in keep_zones:
            bbox = zone.GetBoundingBox()
            x0, y0 = bbox.GetLeft() / 1e6, bbox.GetTop() / 1e6
            x1, y1 = bbox.GetRight() / 1e6, bbox.GetBottom() / 1e6
            outline = zone.Outline()
            layers = set(zone.GetLayerSet().Seq()) & set(ROUTE_LAYERS)
            gy = y0
            while gy <= y1:
                gx = x0
                while gx <= x1:
                    point = pcbnew.VECTOR2I(int(gx * 1e6), int(gy * 1e6))
                    try:
                        inside = outline.Collide(point, 0)
                    except Exception:
                        inside = bbox.Contains(point)
                    if inside:
                        for layer in layers:
                            self.keep_cells.add(
                                (round(gx / GS), round(gy / GS), layer)
                            )
                    gx += GS
                gy += GS

    def _register(self, item, shape, layer):
        bbox = item.GetBoundingBox()
        x0, y0 = bbox.GetLeft() / 1e6, bbox.GetTop() / 1e6
        x1, y1 = bbox.GetRight() / 1e6, bbox.GetBottom() / 1e6
        for bx in range(int(x0 // BUCKET) - 1, int(x1 // BUCKET) + 2):
            for by in range(int(y0 // BUCKET) - 1, int(y1 // BUCKET) + 2):
                self.items[layer][(bx, by)].append((item, shape))

    def _collect_copper(self):
        for item in self.board.GetTracks():
            if isinstance(item, pcbnew.PCB_VIA):
                x, y = mm(item.GetPosition())
                for bx in range(int(x // BUCKET) - 1, int(x // BUCKET) + 2):
                    for by in range(int(y // BUCKET) - 1, int(y // BUCKET) + 2):
                        self.vias[(bx, by)].append(item)
                continue
            layers = set(item.GetLayerSet().Seq()) & set(COPPER_LAYERS)
            for layer in layers:
                try:
                    shape = item.GetEffectiveShape(layer)
                except TypeError:
                    shape = item.GetEffectiveShape()
                self._register(item, shape, layer)

        for footprint in self.board.GetFootprints():
            for pad in footprint.Pads():
                layers = set(pad.GetLayerSet().Seq()) & set(COPPER_LAYERS)
                for layer in layers:
                    try:
                        shape = pad.GetEffectiveShape(layer)
                    except TypeError:
                        shape = pad.GetEffectiveShape()
                    self._register(pad, shape, layer)

    def _in_keepout(self, layer, x, y):
        return (round(x / GS), round(y / GS), layer) in self.keep_cells

    def _inside_edge(self, x, y, margin):
        left = self.edge_bbox.GetLeft() / 1e6 + margin
        top = self.edge_bbox.GetTop() / 1e6 + margin
        right = self.edge_bbox.GetRight() / 1e6 - margin
        bottom = self.edge_bbox.GetBottom() / 1e6 - margin
        return left <= x <= right and top <= y <= bottom

    def hit(self, layer, x, y, margin):
        point = pcbnew.VECTOR2I(int(x * 1e6), int(y * 1e6))
        clearance = int(margin * 1e6)
        bucket = (int(x // BUCKET), int(y // BUCKET))
        for item, shape in self.items[layer].get(bucket, ()):
            if item.GetNetCode() == self.netcode:
                continue
            if shape.Collide(point, clearance):
                return item
        return None

    def via_hit(self, x, y, margin):
        bucket = (int(x // BUCKET), int(y // BUCKET))
        for via in self.vias.get(bucket, ()):
            if via.GetNetCode() == self.netcode:
                continue
            vx, vy = mm(via.GetPosition())
            try:
                width = via.GetWidth(pcbnew.F_Cu)
            except TypeError:
                width = via.GetWidth()
            radius = width / 2e6
            if math.hypot(vx - x, vy - y) < margin + radius:
                return via
        return None

    def free(self, layer, x, y):
        if self._in_keepout(layer, x, y):
            return False
        if not self._inside_edge(x, y, 0.5 + TRACK_WIDTH / 2):
            return False
        return (
            self.hit(layer, x, y, TRACK_MARGIN) is None
            and self.via_hit(x, y, TRACK_MARGIN) is None
        )

    def via_legal(self, x, y):
        if not self._inside_edge(x, y, 0.5 + VIA_DIAMETER / 2):
            return False
        for layer in COPPER_LAYERS:
            if self.hit(layer, x, y, VIA_MARGIN) is not None:
                return False
        return self.via_hit(x, y, VIA_MARGIN) is None

    @staticmethod
    def cells_of_item(item):
        cells = []
        layers = [
            layer for layer in ROUTE_LAYERS
            if layer in set(item.GetLayerSet().Seq())
        ]
        if isinstance(item, pcbnew.PCB_VIA):
            x, y = mm(item.GetPosition())
            for layer in ROUTE_LAYERS:
                cells.append((round(x / GS), round(y / GS), layer, (x, y)))
            return cells
        try:
            x1, y1 = mm(item.GetStart())
            x2, y2 = mm(item.GetEnd())
            count = max(1, int(math.hypot(x2 - x1, y2 - y1) / GS))
            for step in range(count + 1):
                x = x1 + (x2 - x1) * step / count
                y = y1 + (y2 - y1) * step / count
                for layer in layers:
                    cells.append((round(x / GS), round(y / GS), layer, (x, y)))
            return cells
        except Exception:
            pass

        pos = item.GetPosition()
        bbox = item.GetBoundingBox()
        x0, y0 = bbox.GetLeft() / 1e6, bbox.GetTop() / 1e6
        x1, y1 = bbox.GetRight() / 1e6, bbox.GetBottom() / 1e6
        count = max(1, int(max(x1 - x0, y1 - y0) / GS))
        anchor = (pos.x / 1e6, pos.y / 1e6)
        for sx in range(count + 1):
            for sy in range(count + 1):
                x = x0 + (x1 - x0) * sx / count
                y = y0 + (y1 - y0) * sy / count
                for layer in layers:
                    cells.append((round(x / GS), round(y / GS), layer, anchor))
        return cells

    def astar(self, seeds, goals, bounds):
        xmin, ymin, xmax, ymax = bounds
        min_ix, max_ix = math.floor(xmin / GS), math.ceil(xmax / GS)
        min_iy, max_iy = math.floor(ymin / GS), math.ceil(ymax / GS)
        goal_set = set(goals)
        goal_sample = list(goal_set)
        stride = max(1, len(goal_sample) // 300)
        goal_sample = goal_sample[::stride]
        distances = {}
        previous = {}
        queue = []
        for state in seeds:
            distances[state] = 0
            heapq.heappush(queue, (0, state))

        heuristic_cache = {}
        popped = 0
        while queue:
            _, current = heapq.heappop(queue)
            ix, iy, layer = current
            if current in goal_set:
                path = [current]
                while current in previous:
                    current = previous[current]
                    path.append(current)
                return path[::-1]
            popped += 1
            if popped > 1_500_000:
                return None
            x, y = ix * GS, iy * GS
            neighbors = [
                (ix + 1, iy, layer), (ix - 1, iy, layer),
                (ix, iy + 1, layer), (ix, iy - 1, layer),
            ]
            if self.via_legal(x, y):
                for other in ROUTE_LAYERS:
                    if other != layer:
                        neighbors.append((ix, iy, other))

            for next_state in neighbors:
                nx, ny, next_layer = next_state
                if not (min_ix <= nx <= max_ix and min_iy <= ny <= max_iy):
                    continue
                if next_state not in goal_set and not self.free(
                    next_layer, nx * GS, ny * GS
                ):
                    continue
                bend = 0
                prior = previous.get(current)
                if prior is not None and next_layer == layer:
                    old_direction = (ix - prior[0], iy - prior[1])
                    new_direction = (nx - ix, ny - iy)
                    if old_direction != new_direction:
                        bend = 3
                cost = distances[current] + (8 if next_layer != layer else 1) + bend
                if cost >= distances.get(next_state, float("inf")):
                    continue
                distances[next_state] = cost
                hkey = (nx, ny)
                heuristic = heuristic_cache.get(hkey)
                if heuristic is None:
                    heuristic = min(
                        math.hypot(nx - gx, ny - gy)
                        for gx, gy, _ in goal_sample
                    )
                    heuristic_cache[hkey] = heuristic
                heapq.heappush(queue, (cost + heuristic, next_state))
                previous[next_state] = current
        return None

    def add_track(self, x1, y1, x2, y2, layer):
        track = pcbnew.PCB_TRACK(self.board)
        track.SetStart(pcbnew.VECTOR2I(round(x1 * 1e6), round(y1 * 1e6)))
        track.SetEnd(pcbnew.VECTOR2I(round(x2 * 1e6), round(y2 * 1e6)))
        track.SetWidth(round(TRACK_WIDTH * 1e6))
        track.SetLayer(layer)
        track.SetNetCode(self.netcode)
        self.board.Add(track)
        return track

    def add_via(self, x, y):
        via = pcbnew.PCB_VIA(self.board)
        via.SetViaType(pcbnew.VIATYPE_THROUGH)
        via.SetPosition(pcbnew.VECTOR2I(round(x * 1e6), round(y * 1e6)))
        via.SetWidth(round(VIA_DIAMETER * 1e6))
        via.SetDrill(round(VIA_DRILL * 1e6))
        via.SetNetCode(self.netcode)
        self.board.Add(via)
        return via

    def emit_path(self, path, seeds, goals):
        points = [(ix * GS, iy * GS, layer) for ix, iy, layer in path]
        simplified = [points[0]]
        for index in range(1, len(points) - 1):
            ix0, iy0, layer0 = path[index - 1]
            ix1, iy1, layer1 = path[index]
            ix2, iy2, layer2 = path[index + 1]
            if (
                layer0 != layer1
                or layer1 != layer2
                or (ix1 - ix0, iy1 - iy0) != (ix2 - ix1, iy2 - iy1)
            ):
                simplified.append(points[index])
        simplified.append(points[-1])

        first_anchor = seeds.get(path[0])
        if first_anchor and (
            abs(first_anchor[0] - simplified[0][0]) > 1e-6
            or abs(first_anchor[1] - simplified[0][1]) > 1e-6
        ):
            self.add_track(
                first_anchor[0], first_anchor[1],
                simplified[0][0], simplified[0][1], simplified[0][2],
            )
        last_anchor = goals.get(path[-1])
        if last_anchor and (
            abs(last_anchor[0] - simplified[-1][0]) > 1e-6
            or abs(last_anchor[1] - simplified[-1][1]) > 1e-6
        ):
            self.add_track(
                simplified[-1][0], simplified[-1][1],
                last_anchor[0], last_anchor[1], simplified[-1][2],
            )

        vias = 0
        segments = 0
        for index in range(len(simplified) - 1):
            x1, y1, layer1 = simplified[index]
            x2, y2, layer2 = simplified[index + 1]
            if layer1 != layer2:
                self.add_via(x1, y1)
                vias += 1
            else:
                self.add_track(x1, y1, x2, y2, layer1)
                segments += 1
        return segments, vias, simplified


def find_pad(board, reference, number):
    for footprint in board.GetFootprints():
        if str(footprint.GetReference()) != reference:
            continue
        for pad in footprint.Pads():
            if str(pad.GetPadName()) == number:
                return pad
    raise EcoError(f"missing pad {reference}.{number}")


def local_escape_tracks(board, ce_pad):
    """Return the short contiguous GND track branch leaving CE.

    The branch is deliberately limited to tracks whose endpoint graph starts
    at the CE pad centre and stays near U_CHG.  It stops at vias/pads instead
    of walking into the board-wide ground network.
    """
    start = mm(ce_pad.GetPosition())
    tracks = [
        item for item in board.GetTracks()
        if not isinstance(item, pcbnew.PCB_VIA) and item.GetNetname() == "GND"
    ]
    by_endpoint = collections.defaultdict(list)
    for track in tracks:
        a = mm(track.GetStart())
        b = mm(track.GetEnd())
        by_endpoint[key(a)].append((track, b))
        by_endpoint[key(b)].append((track, a))

    center_key = key(start)
    initial = [entry for entry in by_endpoint.get(center_key, [])]
    if not initial:
        return []

    removed = set()
    queue = list(initial)
    furthest = 0.0
    while queue:
        track, opposite = queue.pop(0)
        ident = track.m_Uuid.AsString()
        if ident in removed:
            continue
        ax, ay = mm(track.GetStart())
        bx, by = mm(track.GetEnd())
        if (
            max(ax, bx) < 58
            or min(ax, bx) > 70
            or max(ay, by) < 38
            or min(ay, by) > 46
        ):
            continue
        removed.add(ident)
        furthest = max(
            furthest,
            math.hypot(opposite[0] - start[0], opposite[1] - start[1]),
        )
        if furthest > 8:
            raise EcoError(
                "CE GND escape is larger than expected; refusing broad rip-up"
            )
        opposite_key = key(opposite)
        via_here = any(
            isinstance(item, pcbnew.PCB_VIA)
            and key(mm(item.GetPosition())) == opposite_key
            for item in board.GetTracks()
        )
        if via_here:
            continue
        for next_track, next_opposite in by_endpoint.get(opposite_key, []):
            if next_track.m_Uuid.AsString() not in removed:
                queue.append((next_track, next_opposite))

    return [track for track in tracks if track.m_Uuid.AsString() in removed]


def collect_goal_cells(board, netcode, center, exclude_pad=None):
    goals = {}
    cx, cy = center
    exclude_uuid = (
        exclude_pad.m_Uuid.AsString() if exclude_pad is not None else None
    )
    for item in list(board.GetTracks()):
        if item.GetNetCode() != netcode:
            continue
        pos = item.GetPosition()
        x, y = pos.x / 1e6, pos.y / 1e6
        if abs(x - cx) > 25 or abs(y - cy) > 20:
            continue
        for ix, iy, layer, anchor in TargetedRouter.cells_of_item(item):
            goals.setdefault((ix, iy, layer), anchor)
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            if pad.GetNetCode() != netcode:
                continue
            if exclude_uuid and pad.m_Uuid.AsString() == exclude_uuid:
                continue
            pos = pad.GetPosition()
            x, y = pos.x / 1e6, pos.y / 1e6
            if abs(x - cx) > 25 or abs(y - cy) > 20:
                continue
            for ix, iy, layer, anchor in TargetedRouter.cells_of_item(pad):
                goals.setdefault((ix, iy, layer), anchor)
    return goals


def apply_eco(input_path, output_path):
    board = pcbnew.LoadBoard(str(input_path))
    ce_pad = find_pad(board, "U_CHG", "8")
    vcc_pad = find_pad(board, "U_CHG", "4")
    if vcc_pad.GetNetname() != "VIN":
        raise EcoError(f"U_CHG.4 must already be VIN, not {vcc_pad.GetNetname()!r}")
    vin_net = board.FindNet("VIN")
    if vin_net is None:
        raise EcoError("board has no VIN net")

    if ce_pad.GetNetname() != "VIN":
        escape = local_escape_tracks(board, ce_pad)
        if not escape:
            raise EcoError("U_CHG.8 has no local GND escape to remove")
        for track in escape:
            board.Remove(track)
        ce_pad.SetNet(vin_net)
        try:
            board.BuildListOfNets()
        except Exception:
            pass
        print(f"removed {len(escape)} CE-to-GND escape segment(s)")
    else:
        connectivity = board.GetConnectivity()
        connected = {
            item.m_Uuid.AsString()
            for item in connectivity.GetConnectedItems(ce_pad)
        }
        if vcc_pad.m_Uuid.AsString() in connected:
            print("U_CHG.8 is already connected to U_CHG.4 on VIN; no copper change")
            pcbnew.SaveBoard(str(output_path), board)
            print(f"saved: {output_path}")
            return

    netcode = vin_net.GetNetCode()
    center = mm(ce_pad.GetPosition())
    seeds = {
        (round(center[0] / GS), round(center[1] / GS), pcbnew.F_Cu): center
    }
    goals = collect_goal_cells(board, netcode, center, exclude_pad=ce_pad)
    goals.pop((round(center[0] / GS), round(center[1] / GS), pcbnew.F_Cu), None)
    if not goals:
        raise EcoError("no local VIN copper found as a route target")

    router = TargetedRouter(board, netcode)
    attempts = [
        (52.0, 38.0, 74.0, 52.0),
        (42.0, 30.0, 84.0, 64.0),
        (1.0, 1.0, 119.0, 89.0),
    ]
    path = None
    used_bounds = None
    for bounds in attempts:
        path = router.astar(seeds, goals, bounds)
        if path:
            used_bounds = bounds
            break
    if not path:
        raise EcoError("no DRC-clear copper route from U_CHG.8 to VIN")

    segments, vias, geometry = router.emit_path(path, seeds, goals)
    filler = pcbnew.ZONE_FILLER(board)
    zones = [zone for zone in board.Zones() if not zone.GetIsRuleArea()]
    filler.Fill(zones)
    pcbnew.SaveBoard(str(output_path), board)
    print(
        f"routed U_CHG.8 to VIN: {segments} track segment(s), "
        f"{vias} via(s), bounds={used_bounds}"
    )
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
