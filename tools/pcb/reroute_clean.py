#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""reroute_clean.py — strip broken/redundant copper for a clean re-route.

Removes: zones (rebuilt later), all GND tracks/vias (pour reconnects),
all copper of split nets (freerouting re-routes them clean), orphans.

usage: reroute_clean.py board.kicad_pcb
"""
import sys
import collections
import pcbnew

PCB = sys.argv[1]
board = pcbnew.LoadBoard(PCB)
conn = board.GetConnectivity()

# 1. zones
for z in list(board.Zones()):
    board.Remove(z)

# 2. find split nets: nets whose pads span >1 connected cluster
pad_ids = {}
for fp in board.GetFootprints():
    for p in fp.Pads():
        pad_ids[p.m_Uuid.AsString()] = p

netc = collections.defaultdict(set)
for fp in board.GetFootprints():
    for p in fp.Pads():
        net = p.GetNetname()
        if net.startswith('NC_') or not net:
            continue
        ids = frozenset(x.m_Uuid.AsString() for x in conn.GetConnectedItems(p))
        netc[net].add(ids)

split = {n for n, c in netc.items() if len(c) > 1}
print('split nets:', sorted(split))

# 3. remove tracks+vias on GND or split nets
removed = 0
for t in list(board.GetTracks()):
    if t.GetNetname() == 'GND' or t.GetNetname() in split:
        board.Remove(t)
        removed += 1
print(f'removed {removed} gnd/split copper items')

# 4. orphan strip (zero-pad clusters of remaining copper)
conn = board.GetConnectivity()
try:
    conn.Build(board)
except Exception:
    pass
padset = set(pad_ids)
seen = collections.defaultdict(list)
for t in board.GetTracks():
    ids = frozenset(x.m_Uuid.AsString() for x in conn.GetConnectedItems(t))
    seen[ids].append(t)
orphan = 0
for ids, ts in seen.items():
    if not (ids & padset):
        for t in ts:
            board.Remove(t)
            orphan += 1
print(f'removed {orphan} orphan items')

pcbnew.SaveBoard(PCB, board)
print('saved', PCB)
