# SPDX-License-Identifier: AGPL-3.0-or-later
"""Advisory layout-quality audit for the EcoCell v3 candidate.

DRC proves rules compliance, not layout quality.  This audit measures
geometry a reviewer would check by eye — RF feed lengths, USB pair
symmetry, decoupling proximity, and bus skew — and reports them for the
pre-order review.  It is advisory: it prints findings, it does not fail.
"""

import os
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
PCB = os.path.join(ROOT, "hardware", "release", "v3", "electrical",
                   "ecocell-v3.kicad_pcb")

MM = 1e6


def mm(v):
    return v / MM


board = pcbnew.LoadBoard(PCB)

# net copper: track length and via count per net
lengths = {}
vias = {}
widths = {}
for track in board.GetTracks():
    name = track.GetNetname()
    if isinstance(track, pcbnew.PCB_VIA):
        vias[name] = vias.get(name, 0) + 1
        continue
    lengths[name] = lengths.get(name, 0.0) + mm(track.GetLength())
    widths.setdefault(name, set()).add(round(mm(track.GetWidth()), 3))

pads_by_net = {}
for fp in board.GetFootprints():
    for pad in fp.Pads():
        pads_by_net.setdefault(pad.GetNetname(), []).append(
            (fp.GetReference(), pad))


def net_report(net):
    return (lengths.get(net, 0.0), widths.get(net, set()),
            vias.get(net, 0), len(pads_by_net.get(net, [])))


print("== RF feed geometry (external IPEX antennas; short runs are mandatory) ==")
for net in ("S3_RF_IN", "S3_RF", "LORA_RF", "GNSS_ANT"):
    length, ws, nv, npad = net_report(net)
    verdict = "ok - very short" if length < 15 else         "REVIEW - long RF run on 2-layer board" if length > 25 else "review"
    print(f"  {net}: {length:.1f} mm copper, widths {sorted(ws)}, "
          f"{nv} vias, {npad} pads -> {verdict}")

print("== USB pair ==")
for pair in (("USB_DP_CONN", "USB_DM_CONN"), ("USB_DP_ESD", "USB_DM_ESD"),
             ("USB_DP", "USB_DM")):
    la = lengths.get(pair[0], 0.0)
    lb = lengths.get(pair[1], 0.0)
    print(f"  {pair[0]} {la:.1f} mm vs {pair[1]} {lb:.1f} mm, "
          f"skew {abs(la - lb):.1f} mm")

print("== decoupling proximity (power pin to nearest same-net cap pad) ==")
cap_pad_by_net = {}
for fp in board.GetFootprints():
    if not fp.GetReference().startswith("C"):
        continue
    nets = {pad.GetNetname() for pad in fp.Pads()}
    for net in nets - {"GND"}:
        for pad in fp.Pads():
            if pad.GetNetname() == net:
                cap_pad_by_net.setdefault(net, []).append(
                    (fp.GetReference(), pad.GetPosition()))


def dist_mm(a, b):
    return mm((a - b).EuclideanNorm())


for net, refs in (("SYS_3V3", {"U5", "U_S3", "U15", "U9"}),
                  ("CAM_3V3", {"J5"}), ("CAM_2V8", {"J5"})):
    if net not in pads_by_net:
        continue
    caps = cap_pad_by_net.get(net, [])
    if not caps:
        print(f"  {net}: NO capacitor pads found - REVIEW")
        continue
    worst = 0.0
    worst_at = ""
    checked = 0
    for fp in board.GetFootprints():
        if fp.GetReference() not in refs:
            continue
        for pad in fp.Pads():
            if pad.GetNetname() != net:
                continue
            checked += 1
            near = min(dist_mm(pad.GetPosition(), cp) for _, cp in caps)
            if near > worst:
                worst = near
                worst_at = f"{fp.GetReference()}.{pad.GetNumber()}"
    verdict = "ok" if worst < 6.0 else "REVIEW - distant decoupling"
    print(f"  {net}: {checked} IC power pads checked, worst distance "
          f"{worst:.1f} mm at {worst_at} -> {verdict}")

print("== parallel bus length spread (skew review aid, not timing closure) ==")
for prefix, members in (("CAM_D", [f"CAM_D{i}" for i in range(8)]),
                        ("SDMMC", ["SDMMC_CK", "SDMMC_CMD"] +
                         [f"SDMMC_D{i}" for i in range(4)])):
    ls = [(n, lengths.get(n, 0.0)) for n in members]
    lo = min(l for _, l in ls)
    hi = max(l for _, l in ls)
    print(f"  {prefix}: min {lo:.1f} mm max {hi:.1f} mm "
          f"spread {hi - lo:.1f} mm")

print("== stitching ==")
print(f"  GND vias: {vias.get('GND', 0)}")
print("advisory audit complete - findings feed the pre-order review")
