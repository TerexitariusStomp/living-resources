#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Export quote-stage STL meshes for the v3 mechanical engineering articles.

The outputs are manufacturing aids for quote and fit-check work, not
production-released CAD. Machine shops must confirm dimensions, material,
tooling and tolerances against the controlled SCAD sources and the notes in
KIT-BOM.csv before machining.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MECH = ROOT / "hardware/release/v3/mechanical"
CAD = MECH / "cad"
OUT = MECH / "order-files"

EXPORTS = (
    (
        "land_adapter_plate.stl",
        CAD / "enclosure_land_plate.scad",
        (),
    ),
    (
        "water_internal_sled.stl",
        CAD / "enclosure_water_sled.scad",
        (),
    ),
    (
        "water_endcap_dry.stl",
        CAD / "enclosure_water_endcap.scad",
        ("pen_holes=[]", "test_port=false"),
    ),
    (
        "water_endcap_pressure_test.stl",
        CAD / "enclosure_water_endcap.scad",
        ("pen_holes=[]", "test_port=true"),
    ),
    (
        "water_endcap_wet_candidate.stl",
        CAD / "enclosure_water_endcap.scad",
        (),
    ),
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    if not OUT.is_dir():
        raise SystemExit(f"missing output directory: {OUT}")
    manifest = {
        "schema": "ecocell-v3-mechanical-meshes/1",
        "status": "engineering-quote-and-fit-check-only",
        "source_revision": "v3.2-engineering-candidate",
        "files": {},
    }
    for name, source, definitions in EXPORTS:
        output = OUT / name
        command = ["openscad"]
        for definition in definitions:
            command.extend(["-D", definition])
        command.extend(["-o", str(output), str(source)])
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode or not output.is_file() or output.stat().st_size == 0:
            print(result.stdout, file=sys.stdout)
            print(result.stderr, file=sys.stderr)
            raise SystemExit(f"OpenSCAD export failed: {name}")
        manifest["files"][name] = {
            "source": str(source.relative_to(ROOT)),
            "sha256": sha256(output),
            "bytes": output.stat().st_size,
            "openscad_defines": list(definitions),
        }
        print(f"{name}: {output.stat().st_size} bytes")

    manifest_path = OUT / "MANIFEST.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"manifest: {manifest_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
