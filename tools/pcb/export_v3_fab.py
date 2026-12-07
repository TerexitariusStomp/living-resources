# SPDX-License-Identifier: AGPL-3.0-or-later
"""export_v3_fab.py — regenerate EcoCell v3 fabrication outputs.

Gerbers + drill + CPL + fab zip + netlist + ERC + schematic PDF into
hardware/release/v3/electrical/. Run after route_v3.py is DRC-clean.
"""
import os
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ELEC = os.path.normpath(os.path.join(
    HERE, "..", "..", "hardware", "release", "v3", "electrical"))
PCB = os.path.join(ELEC, "ecocell-v3.kicad_pcb")
SCH = os.path.join(ELEC, "ecocell-v3.kicad_sch")
FAB = os.path.join(ELEC, "fab")
os.makedirs(FAB, exist_ok=True)

LAYERS = ("F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,"
          "F.Paste,B.Paste,Edge.Cuts,F.Courtyard,B.Courtyard,"
          "F.Fab,B.Fab,F.Adhesive,B.Adhesive,User.Comments")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("$", " ".join(cmd))
        print(r.stdout[-2000:])
        print(r.stderr[-2000:], file=sys.stderr)
        sys.exit(1)
    return r


run(["kicad-cli", "pcb", "export", "gerbers", PCB,
     "--layers", LAYERS, "--subtract-soldermask", "--no-x2",
     "-o", os.path.join(FAB, "")])
run(["kicad-cli", "pcb", "export", "drill", PCB,
     "-o", os.path.join(FAB, "")])
run(["kicad-cli", "pcb", "export", "pos", PCB,
     "--units", "mm", "--format", "csv",
     "-o", os.path.join(ELEC, "ecocell-v3-cpl.csv")])
run(["kicad-cli", "sch", "export", "pdf", SCH,
     "-o", os.path.join(ELEC, "ecocell-v3-schematic.pdf")])
run(["kicad-cli", "sch", "erc", SCH,
     "-o", os.path.join(ELEC, "erc-report.txt"), "--format", "report"])

# fab zip: gerber + drill files only
zpath = os.path.join(ELEC, "ecocell-v3-fab.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(FAB)):
        if f.endswith((".gbl", ".gbs", ".gbp", ".gbo", ".gm1",
                       ".gtl", ".gts", ".gtp", ".gto", ".gbr",
                       ".gba", ".drl", ".gbrjob")):
            z.write(os.path.join(FAB, f), f)
print("fab zip written:", zpath)

# JLCPCB-format CPL straight from the board: SMT parts only, top side.
import csv
import pcbnew

b = pcbnew.LoadBoard(PCB)
cpl = []
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if ref.startswith(("H", "FID", "J", "TP")):
        continue  # mounting holes, fiducials, hand-fit connectors, testpoints
    has_smd = any(p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
                  for p in fp.Pads())
    if not has_smd:
        continue
    pos = fp.GetPosition()
    cpl.append([ref, round(pcbnew.ToMM(pos.x), 3), round(pcbnew.ToMM(pos.y), 3),
                "B" if fp.IsFlipped() else "T",
                round(fp.GetOrientationDegrees() % 360, 3)])

def key(r):
    return (r[0][0], int("".join(c for c in r[0] if c.isdigit()) or 0))

cpl.sort(key=key)
out = os.path.join(ELEC, "..", "quote-pack", "jlcpcb", "CPL.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writerows(cpl)
print("CPL:", len(cpl), "placements ->", out)
