# SPDX-License-Identifier: AGPL-3.0-or-later
"""export_v3_fab.py — regenerate EcoCell v3 manufacturing outputs.

Gerbers, drill, BOM/CPL, fab zip, netlist, ERC, STEP, and schematic PDF into
hardware/release/v3/. The exporter refuses error-level DRC or parity failures.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbnew
from route_v3 import check_power_track_widths, configure_routing_netclasses

if not os.environ.get("KICAD10_3DMODEL_DIR"):
    user_model_dir = os.path.join(
        os.path.expanduser("~"), ".local", "share", "kicad", "3dmodels")
    if os.path.isdir(user_model_dir):
        os.environ["KICAD10_3DMODEL_DIR"] = user_model_dir

ELEC = os.path.normpath(os.path.join(
    HERE, "..", "..", "hardware", "release", "v3", "electrical"))
MECH = os.path.normpath(os.path.join(ELEC, "..", "mechanical"))
PCB = os.path.join(ELEC, "ecocell-v3.kicad_pcb")
DSN = os.path.join(ELEC, "ecocell-v3.dsn")
SCH = os.path.join(ELEC, "ecocell-v3.kicad_sch")
FAB = os.path.join(ELEC, "fab")
os.makedirs(FAB, exist_ok=True)
os.makedirs(MECH, exist_ok=True)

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


# Gate manufacturing exports on error-level DRC and the complete parity
# audit. Keep full reports in the package for review.
run(["kicad-cli", "pcb", "drc", PCB, "--severity-error",
     "--schematic-parity", "--exit-code-violations",
     "-o", os.path.join(ELEC, "drc-report.txt")])
run(["kicad-cli", "pcb", "drc", PCB, "--severity-all",
     "-o", os.path.join(ELEC, "drc-report-all.txt")])
run(["kicad-cli", "pcb", "drc", PCB, "--severity-all",
     "--schematic-parity",
     "-o", os.path.join(ELEC, "drc-parity-report-all.txt")])
run([sys.executable, os.path.join(HERE, "audit_v3_parity.py")])
candidate_board = pcbnew.LoadBoard(PCB)
try:
    check_power_track_widths(candidate_board)
except ValueError as exc:
    sys.exit(str(exc))
configure_routing_netclasses(candidate_board)
if not pcbnew.ExportSpecctraDSN(candidate_board, DSN):
    sys.exit("failed to export Specctra DSN from the current board")

# Export into a fresh directory so stale Gerbers can never leak into the zip.
with tempfile.TemporaryDirectory(prefix="ecocell-v3-fab-", dir=ELEC) as fab_work:
    run(["kicad-cli", "pcb", "export", "gerbers", PCB,
         "--layers", LAYERS, "--subtract-soldermask", "--no-x2",
         "-o", os.path.join(fab_work, "")])
    run(["kicad-cli", "pcb", "export", "drill", PCB,
         "-o", os.path.join(fab_work, "")])
    for filename in os.listdir(fab_work):
        shutil.copy2(os.path.join(fab_work, filename),
                     os.path.join(FAB, filename))

    # Fab zip: only files emitted in this export invocation.
    zpath = os.path.join(ELEC, "ecocell-v3-fab.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(fab_work)):
            if f.endswith((".gbl", ".gbs", ".gbp", ".gbo", ".gm1",
                           ".gtl", ".gts", ".gtp", ".gto", ".gbr",
                           ".gba", ".drl", ".gbrjob")):
                z.write(os.path.join(fab_work, f), f)

run(["kicad-cli", "pcb", "export", "pos", PCB,
     "--units", "mm", "--format", "csv",
     "-o", os.path.join(ELEC, "ecocell-v3-cpl.csv")])
run(["kicad-cli", "sch", "export", "pdf", SCH,
     "-o", os.path.join(ELEC, "ecocell-v3-schematic.pdf")])
run(["kicad-cli", "sch", "export", "netlist", SCH,
     "-o", os.path.join(ELEC, "ecocell-v3.net")])
run(["kicad-cli", "sch", "erc", SCH,
     "-o", os.path.join(ELEC, "erc-report.txt"), "--format", "report"])
step_result = run([
    "kicad-cli", "pcb", "export", "step", PCB, "--force",
    "-o", os.path.join(MECH, "ecocell-v3-board.step"),
])
with open(os.path.join(MECH, "step-export.log"), "w") as f:
    f.write(step_result.stdout)
    f.write(step_result.stderr)

# KiCad emits trailing spaces on some STEP entity lines; strip them so the
# generated artifact does not trip whitespace hygiene checks.
step_path = os.path.join(MECH, "ecocell-v3-board.step")
with open(step_path, encoding="utf-8") as sf:
    step_lines = sf.read().splitlines()
with open(step_path, "w", encoding="utf-8") as sf:
    sf.write("\n".join(line.rstrip() for line in step_lines) + "\n")

print("fab zip written:", zpath)

# JLCPCB-format CPL straight from the board: SMT parts only, top side.
import csv
b = candidate_board
cpl = []
required_cpl = []
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if ref.startswith(("H", "FID", "TP")) or fp.IsDNP():
        continue  # exclude mechanical, test, and explicit DNP footprints
    has_smd = any(p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
                  for p in fp.Pads())
    if not has_smd:
        continue
    pos = fp.GetPosition()
    cpl.append([ref, round(pcbnew.ToMM(pos.x), 3), round(pcbnew.ToMM(pos.y), 3),
                "B" if fp.IsFlipped() else "T",
                round(fp.GetOrientationDegrees() % 360, 3)])
    required_cpl.append([
        ref, fp.GetValue(), fp.GetFPID().GetLibItemName(),
        round(pcbnew.ToMM(pos.x), 3), round(-pcbnew.ToMM(pos.y), 3),
        round(fp.GetOrientationDegrees() % 360, 3),
        "bottom" if fp.IsFlipped() else "top",
    ])

def key(r):
    return (r[0][0], int("".join(c for c in r[0] if c.isdigit()) or 0))

cpl.sort(key=key)
required_cpl.sort(key=lambda r: (r[0][0], int("".join(c for c in r[0] if c.isdigit()) or 0)))
out = os.path.join(ELEC, "..", "quote-pack", "jlcpcb", "CPL.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writerows(cpl)
print("CPL:", len(cpl), "placements ->", out)

bom_source = os.path.join(ELEC, "BOM-CONTROLLED.csv")
bom_out = os.path.join(ELEC, "..", "quote-pack", "jlcpcb", "BOM.csv")
with open(bom_source, newline="") as source:
    bom_rows = list(csv.DictReader(source))
if any(not row.get("LCSC Part #", "").strip() for row in bom_rows):
    sys.exit("controlled BOM contains an empty LCSC part number")
bom_refs = {
    ref.strip()
    for row in bom_rows
    for ref in row.get("Designator", "").split(",")
    if ref.strip()
}
cpl_refs = {row[0] for row in cpl}
if bom_refs != cpl_refs:
    missing = sorted(cpl_refs - bom_refs)
    extra = sorted(bom_refs - cpl_refs)
    sys.exit(f"BOM/CPL board coverage mismatch: BOM missing={missing}, "
             f"BOM extra={extra}")
with open(bom_out, "w", newline="") as target:
    writer = csv.DictWriter(target, fieldnames=[
        "Comment", "Designator", "Footprint", "LCSC Part #",
    ], lineterminator="\n")
    writer.writeheader()
    writer.writerows(bom_rows)
print("BOM:", len(bom_rows), "grouped lines ->", bom_out)

required_out = os.path.join(ELEC, "CPL-REQUIRED.csv")
with open(required_out, "w", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["Ref", "Val", "Package", "PosX", "PosY", "Rot", "Side"])
    writer.writerows(required_cpl)
print("CPL requirement list:", len(required_cpl), "placements ->", required_out)
