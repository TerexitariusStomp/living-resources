#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check v3 board mounting geometry and mechanical quote-package integrity."""

import csv
import hashlib
import json
import re
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
REL = ROOT / "hardware/release/v3"
PCB = REL / "electrical/ecocell-v3.kicad_pcb"
EXPECTED_HOLES = {
    "H1": (40.0, 4.0),
    "H2": (80.0, 4.0),
    "H3": (4.0, 76.0),
    "H4": (106.0, 76.0),
}
PLATE_INSERTS = ((14.0, 8.0), (146.0, 8.0), (14.0, 92.0), (146.0, 92.0))
PLATE_BOARD_ORIGIN = (20.0, 10.0)


def fail(message: str) -> None:
    raise SystemExit(f"v3 mechanical check: FAIL: {message}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_board_holes() -> None:
    board = pcbnew.LoadBoard(str(PCB))
    footprints = {str(fp.GetReference()): fp for fp in board.GetFootprints()}
    for reference, expected in EXPECTED_HOLES.items():
        fp = footprints.get(reference)
        if fp is None:
            fail(f"missing {reference}")
        pads = list(fp.Pads())
        if len(pads) != 1:
            fail(f"{reference} must have one NPTH pad")
        pad = pads[0]
        if pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
            fail(f"{reference} is not non-plated")
        pos = fp.GetPosition()
        actual = (pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y))
        if any(abs(a - b) > 0.001 for a, b in zip(actual, expected)):
            fail(f"{reference} is at {actual}, expected {expected}")
        drill = pcbnew.ToMM(pad.GetDrillSize().x)
        if abs(drill - 2.7) > 0.001:
            fail(f"{reference} drill is {drill} mm, expected 2.7 mm")
    print("PASS: H1-H4 are 2.7 mm NPTH at the released board coordinates")


def check_cad_pattern() -> None:
    expected = "[[40, 4], [80, 4], [4, 76], [106, 76]]"
    for relative in (
        "mechanical/cad/enclosure_land_plate.scad",
        "mechanical/cad/enclosure_water_sled.scad",
    ):
        text = (REL / relative).read_text(encoding="utf-8")
        if expected not in text:
            fail(f"{relative} does not match board H1-H4")
    land = (REL / "mechanical/cad/enclosure_land_plate.scad").read_text(
        encoding="utf-8"
    )
    if "plate_t      = 3" not in land or "board_off_x  = 20" not in land:
        fail("land adapter thickness/origin does not match the released package")
    if "board_off_y  = 10" not in land:
        fail("land adapter board Y-origin does not match the released package")
    for reference, (hole_x, hole_y) in EXPECTED_HOLES.items():
        hx = PLATE_BOARD_ORIGIN[0] + hole_x
        hy = PLATE_BOARD_ORIGIN[1] + hole_y
        closest = min(
            ((hx - ix) ** 2 + (hy - iy) ** 2) ** 0.5
            for ix, iy in PLATE_INSERTS
        )
        if closest < 4.0:
            fail(
                f"land plate {reference} conflicts with a Hammond insert "
                f"hole ({closest:.2f} mm center spacing)"
            )
    endcap = (REL / "mechanical/cad/enclosure_water_endcap.scad").read_text(
        encoding="utf-8"
    )
    if "test_port_tap_d = 5.0" not in endcap:
        fail("water cap is missing the M6 x 1 test-port tap drill")
    if "cylinder(d = test_port_tap_d, h = cap_t + 2)" not in endcap:
        fail("water test port is not modeled through the cap")
    print("PASS: land plate and water sled use the board mounting pattern")


def check_bom() -> None:
    path = REL / "mechanical/KIT-BOM.csv"
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    keyed = {(r["variant"], r["item"]): r for r in rows}
    # Deployment-dependent and validation-dependent controls that may never
    # be represented as orderable. Engineering-quote-candidate rows are
    # acceptable only because COMPLETE-KIT-SELECTIONS.md freezes their specs
    # AND their notes carry the validation-on-arrival requirement.
    must_remain_blocked = {
        ("shared", "PCBA"): {"blocked-for-order"},
        ("shared", "identity labels"): {"blocked-for-deployment"},
        ("shared", "quick-start"): {"blocked-for-deployment"},
        ("water", "C4D electrode rings"): {"deferred", "blocked"},
    }
    for key, allowed in must_remain_blocked.items():
        row = keyed.get(key)
        if row is None or row["procurement_status"] not in allowed:
            fail(f"{key} must not be represented as orderable")
    forbidden_statuses = {
        "orderable",
        "production-approved",
        "released",
        "ready-to-order",
        "validated",
    }
    for row in rows:
        if row["procurement_status"] in forbidden_statuses:
            fail(
                f"{row['variant']}/{row['item']} uses status "
                f"{row['procurement_status']}; nothing may be represented as "
                "fully orderable while validation gates are open"
            )
        if row["procurement_status"] in {
            "engineering-quote-candidate",
            "experimental-fabrication",
        } and not any(
            word in row["validation_or_order_note"].lower()
            for word in ("valid", "verif", "measure", "confirm", "test", "proof", "review", "unvalidated")
        ):
            fail(
                f"{row['variant']}/{row['item']} is a quote candidate without "
                "a validation-on-arrival requirement in its note"
            )
    if any("TBD" in value.upper() for row in rows for value in row.values()):
        fail("KIT-BOM contains an unresolved TBD placeholder; use a blocker status")
    print("PASS: kit items carry frozen specs with validation requirements; none represented as validated")


def check_order_package_hashes() -> None:
    package = (REL / "ENGINEERING-ORDER-PACKAGE.md").read_text(encoding="utf-8")
    artifacts = {
        "PCB source": REL / "electrical/ecocell-v3.kicad_pcb",
        "schematic source": REL / "electrical/ecocell-v3.kicad_sch",
        "PCBA fabrication ZIP": REL / "electrical/ecocell-v3-fab.zip",
        "controlled JLC-format BOM": REL / "quote-pack/jlcpcb/BOM.csv",
        "controlled JLC-format CPL": REL / "quote-pack/jlcpcb/CPL.csv",
        "U5 engineering image": ROOT / "firmware/u5/build/ecocell-u5.bin",
        "S3 engineering image": ROOT / "firmware/s3/build/ecocell-s3.bin",
    }
    for label, path in artifacts.items():
        match = re.search(
            rf"^\| {re.escape(label)} \| `([0-9a-f]{{64}})` \|$",
            package,
            re.MULTILINE,
        )
        if match is None:
            fail(f"missing 64-hex hash for {label} in engineering package")
        if not path.is_file():
            fail(f"missing artifact for {label}: {path}")
        if sha256(path) != match.group(1):
            fail(f"engineering package hash is stale for {path}")
    if (REL / "quote-pack/jlcpcb/gerbers-ecocell-v3.zip").exists():
        fail("stale Gerber ZIP remains in active quote inputs")
    print("PASS: engineering package hashes match current controlled inputs")


def check_mesh_manifest() -> None:
    directory = REL / "mechanical/order-files"
    manifest_path = directory / "MANIFEST.json"
    if not manifest_path.is_file():
        fail("missing mechanical STL hash manifest")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected = {
        "land_adapter_plate.stl",
        "water_internal_sled.stl",
        "water_endcap_dry.stl",
        "water_endcap_pressure_test.stl",
        "water_endcap_wet_candidate.stl",
    }
    if set(manifest.get("files", {})) != expected:
        fail("mechanical STL manifest does not cover the expected quote meshes")
    for name, entry in manifest["files"].items():
        path = directory / name
        if not path.is_file() or path.stat().st_size != entry.get("bytes"):
            fail(f"missing or wrong-size mechanical mesh: {name}")
        if sha256(path) != entry.get("sha256"):
            fail(f"mechanical mesh hash mismatch: {name}")
    if manifest.get("status") != "engineering-quote-and-fit-check-only":
        fail("mechanical meshes must remain engineering-only")
    print(f"PASS: {len(expected)} mechanical meshes match their SHA-256 manifest")


def main() -> int:
    check_board_holes()
    check_cad_pattern()
    check_bom()
    check_order_package_hashes()
    check_mesh_manifest()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
