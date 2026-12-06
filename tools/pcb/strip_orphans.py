#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""strip_orphans.py — remove copper that connects nothing to nothing.

Orphan clusters (no pad) are pure wall material: they block every other
net while carrying no connectivity.  Also removes isolated pad stubs
(pad clusters of a few tracks that don't reach the net's main cluster)
so re-routing starts from a clean pad.

usage: strip_orphans.py board.kicad_pcb [--keep-stubs]
"""
import sys
import collections
import pcbnew

PCB = sys.argv[1]
board = pcbnew.LoadBoard(PCB)
conn = board.GetConnectivity()

pad_ids = set()
for fp in board.GetFootprints():
    for p in fp.Pads():
        pad_ids.add(p.m_Uuid.AsString())

# cluster copper items by connectivity
clusters = collections.defaultdict(list)
seen = {}
items = list(board.GetTracks())
for t in items:
    ids = frozenset(x.m_Uuid.AsString() for x in conn.GetConnectedItems(t))
    seen.setdefault(ids, []).append(t)

removed = 0
for ids, ts in list(seen.items()):
    has_pad = bool(ids & pad_ids)
    ntracks = len(ts)
    if not has_pad:
        # orphan cluster: strip entirely
        for t in ts:
            board.Remove(t)
            removed += 1
    elif '--keep-stubs' not in sys.argv and ntracks <= 2:
        # isolated pad stub (failed escape). only strip if the cluster is
        # tiny relative to the net — the pad keeps its net membership.
        net = ts[0].GetNetname()
        if net and net != 'GND':
            big = max((len(v) for k, v in seen.items()
                       if v[0].GetNetname() == net), default=0)
            if big > ntracks + 2:
                for t in ts:
                    board.Remove(t)
                    removed += 1

pcbnew.SaveBoard(PCB, board)
print(f'removed {removed} orphan/stub copper items, saved {PCB}')
