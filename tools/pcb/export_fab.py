#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Export and package the Ocean fabrication and first-article review files."""

import hashlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REL = ROOT / "hardware/release/electrical"
PCB = REL / "ecocell-ocean.kicad_pcb"
FAB = REL / "fab"
ASSEMBLY = ROOT / "hardware/release/assembly"
ARCHIVE = REL / "ecocell-ocean-fab.zip"
LAYERS = (
    "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,"
    "B.Silkscreen,F.Paste,B.Paste,Edge.Cuts"
)
PACKAGE_DOCS = {
    ROOT / "hardware/release/FAB-NOTES.md": "docs/FAB-NOTES.md",
    ROOT / "hardware/release/BOM-LIFECYCLE.md": "docs/BOM-LIFECYCLE.md",
    ROOT / "hardware/release/DFM-REVIEW.md": "docs/DFM-REVIEW.md",
    ROOT / "hardware/release/HARNESS.md": "docs/HARNESS.md",
    ROOT / "hardware/release/TEST-PLAN.md": "docs/TEST-PLAN.md",
    ROOT / "hardware/release/UNIT-TRAVELER.md": "docs/UNIT-TRAVELER.md",
    ROOT / "hardware/release/assembly/ASSEMBLY-NOTES.md": "docs/ASSEMBLY-NOTES.md",
    REL / "ECO-TP4056-CE.md": "docs/ECO-TP4056-CE.md",
    REL / "BRING-UP.md": "docs/BRING-UP.md",
    REL / "PRODUCTION-READINESS.md": "docs/PRODUCTION-READINESS.md",
    REL / "OCEAN-R0-DISPOSITION.md": "docs/OCEAN-R0-DISPOSITION.md",
    REL / "ECO-TP4056-TEMP.md": "docs/ECO-TP4056-TEMP.md",
    REL / "ECO-DEBUG-ACCESS.md": "docs/ECO-DEBUG-ACCESS.md",
}


def run(command):
    command = [str(arg) for arg in command]
    print("$", " ".join(command))
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.returncode:
        if result.stderr:
            print(result.stderr, file=sys.stderr, end="")
        raise SystemExit(result.returncode)
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")


def generate_assembly_drawing(layers, output, mirror=False):
    command = [
        "kicad-cli", "pcb", "export", "svg",
        "--layers", layers,
        "--mode-single",
        "--black-and-white",
        "--page-size-mode", "2",
        "--fit-page-to-board",
        "--exclude-drawing-sheet",
        "--output", output,
    ]
    if mirror:
        command.append("--mirror")
    command.append(PCB)
    run(command)
    normalized = "\n".join(
        line.rstrip() for line in Path(output).read_text(encoding="utf-8").splitlines()
    )
    Path(output).write_text(normalized + "\n", encoding="utf-8")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest():
    names = sorted(
        path.relative_to(FAB).as_posix()
        for path in FAB.rglob("*")
        if path.is_file() and path.name != "MANIFEST.sha256"
    )
    aggregate = hashlib.sha256()
    for name in names:
        aggregate.update(name.encode() + b"\0" + (FAB / name).read_bytes())

    manifest = FAB / "MANIFEST.sha256"
    with manifest.open("w", encoding="utf-8", newline="\n") as output:
        output.write("# EcoCell Ocean R0 historical reference package — not for production\n")
        output.write("# sha256 of (name\\0 + contents) concat, file order: sorted\n")
        output.write(aggregate.hexdigest() + "\n")
        for name in names:
            output.write(f"{sha256(FAB / name)}  {name}\n")

    with zipfile.ZipFile(ARCHIVE, "w", zipfile.ZIP_DEFLATED) as package:
        for name in [*names, "MANIFEST.sha256"]:
            package.write(FAB / name, arcname=name)
    print(f"fab outputs: {len(names)} files; archive: {ARCHIVE}")


def main():
    if not PCB.is_file():
        raise SystemExit(f"missing authoritative PCB: {PCB}")
    if not (REL / "ecocell-ocean-bom.csv").is_file():
        raise SystemExit("missing controlled BOM source")

    FAB.mkdir(parents=True, exist_ok=True)
    (FAB / "assembly").mkdir(exist_ok=True)
    (FAB / "docs").mkdir(exist_ok=True)
    ASSEMBLY.mkdir(parents=True, exist_ok=True)

    run([
        "kicad-cli", "pcb", "export", "gerbers", PCB,
        "--layers", LAYERS,
        "--subtract-soldermask",
        "--no-x2",
        "-o", FAB / "ecocell-ocean",
    ])
    run([
        "kicad-cli", "pcb", "export", "drill", PCB,
        "--format", "excellon",
        "--excellon-separate-th",
        "--drill-origin", "plot",
        "-o", FAB / "ecocell-ocean",
    ])
    run([
        "kicad-cli", "pcb", "export", "pos", PCB,
        "--format", "csv",
        "--units", "mm",
        "--side", "both",
        "--smd-only",
        "-o", FAB / "ecocell-ocean-cpl.csv",
    ])
    run([
        sys.executable,
        ROOT / "tools/pcb/export_bom.py",
        "--board", PCB,
        "--source", REL / "ecocell-ocean-bom.csv",
        "--output", FAB / "ecocell-ocean-bom.csv",
    ])

    top = ASSEMBLY / "assy-top.svg"
    bottom = ASSEMBLY / "assy-bottom.svg"
    generate_assembly_drawing("F.Fab,F.Silkscreen,Edge.Cuts", top)
    generate_assembly_drawing("B.Fab,B.Silkscreen,Edge.Cuts", bottom, mirror=True)
    shutil.copy2(top, FAB / "assembly/assy-top.svg")
    shutil.copy2(bottom, FAB / "assembly/assy-bottom.svg")

    for source, target in PACKAGE_DOCS.items():
        if not source.is_file():
            raise SystemExit(f"missing required release document: {source}")
        destination = FAB / target
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)

    write_manifest()
    run([sys.executable, ROOT / "tools/pcb/update_ocean_manifest.py"])
    run([sys.executable, ROOT / "tools/pcb/check_ocean_fab.py"])
    run([sys.executable, ROOT / "tools/pcb/check_ocean_harness.py"])


if __name__ == "__main__":
    main()
