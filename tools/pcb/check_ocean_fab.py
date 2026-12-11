#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check Ocean BOM/CPL coverage, fabrication hashes, and ZIP integrity."""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path

import pcbnew
from export_bom import build_bom


ROOT = Path(__file__).resolve().parents[2]
REL = ROOT / "hardware/release/electrical"
PCB = REL / "ecocell-ocean.kicad_pcb"
FAB = REL / "fab"
ARCHIVE = REL / "ecocell-ocean-fab.zip"
BOM_FIELDS = {
    "Qty", "References", "Value", "Footprint", "Manufacturer", "MPN",
    "Alternate", "Layer", "Assembly", "Status", "Notes",
}
CPL_FIELDS = {"Ref", "Val", "Package", "PosX", "PosY", "Rot", "Side"}
REQUIRED_FAB = {
    "ecocell-ocean/ecocell-ocean-F_Cu.gtl",
    "ecocell-ocean/ecocell-ocean-In1_Cu.g1",
    "ecocell-ocean/ecocell-ocean-In2_Cu.g2",
    "ecocell-ocean/ecocell-ocean-B_Cu.gbl",
    "ecocell-ocean/ecocell-ocean-F_Mask.gts",
    "ecocell-ocean/ecocell-ocean-B_Mask.gbs",
    "ecocell-ocean/ecocell-ocean-F_Paste.gtp",
    "ecocell-ocean/ecocell-ocean-B_Paste.gbp",
    "ecocell-ocean/ecocell-ocean-F_Silkscreen.gto",
    "ecocell-ocean/ecocell-ocean-B_Silkscreen.gbo",
    "ecocell-ocean/ecocell-ocean-Edge_Cuts.gm1",
    "ecocell-ocean/ecocell-ocean-PTH.drl",
    "ecocell-ocean/ecocell-ocean-NPTH.drl",
    "ecocell-ocean-cpl.csv",
    "ecocell-ocean-bom.csv",
    "assembly/assy-top.svg",
    "assembly/assy-bottom.svg",
    "docs/BOM-LIFECYCLE.md",
    "docs/ECO-TP4056-CE.md",
    "docs/OCEAN-R0-DISPOSITION.md",
    "docs/ECO-TP4056-TEMP.md",
    "docs/ECO-DEBUG-ACCESS.md",
}


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def ref_key(ref):
    digits = "".join(char for char in ref if char.isdigit())
    return ref[:1], int(digits) if digits else 0, ref


def expected_cpl_refs(board):
    result = set()
    for footprint in board.GetFootprints():
        attrs = footprint.GetAttributes()
        if attrs & pcbnew.FP_EXCLUDE_FROM_POS_FILES:
            continue
        if attrs & pcbnew.FP_SMD and not attrs & pcbnew.FP_THROUGH_HOLE:
            result.add(str(footprint.GetReference()))
    return result


def check_bom(board):
    path = FAB / "ecocell-ocean-bom.csv"
    rows = read_csv(path)
    if not rows or not BOM_FIELDS.issubset(rows[0]):
        raise ValueError(f"BOM missing fields: {sorted(BOM_FIELDS - set(rows[0] if rows else []))}")
    expected_rows, _, expected_part_count = build_bom(
        board, REL / "ecocell-ocean-bom.csv"
    )
    expected_rows = [
        {key: str(value) for key, value in row.items()}
        for row in expected_rows
    ]
    if rows != expected_rows:
        raise ValueError("exported BOM differs from controlled BOM/authoritative PCB")

    board_refs = {
        str(fp.GetReference())
        for fp in board.GetFootprints()
        if not (
            fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM
            or str(fp.GetReference()) == "REF**"
            or str(fp.GetReference()).startswith(("FID", "H"))
        )
    }
    seen = set()
    smt_refs = set()
    holds = []
    offboard_refs = set()
    pcb_part_count = 0
    for row in rows:
        refs = [ref.strip() for ref in row["References"].split(",") if ref.strip()]
        qty = int(row["Qty"])
        if qty != len(refs):
            raise ValueError(f"{row['References']}: quantity/reference count mismatch")
        missing_fields = [
            field for field in ("Manufacturer", "MPN", "Status", "Assembly")
            if not row[field].strip()
        ]
        if missing_fields:
            raise ValueError(f"{row['References']}: missing {', '.join(missing_fields)}")
        for ref in refs:
            if ref in seen:
                raise ValueError(f"BOM reference repeated: {ref}")
            seen.add(ref)
            if row["Assembly"] == "OFFBOARD":
                offboard_refs.add(ref)
                continue
            if ref not in board_refs:
                raise ValueError(f"BOM reference not present on board: {ref}")
            pcb_part_count += 1
            if row["Assembly"] == "SMT":
                smt_refs.add(ref)
        if row["Status"] in {"HOLD", "REVIEW"}:
            holds.append((row["References"], row["Status"], row["Notes"]))

    if board_refs != seen - offboard_refs:
        missing = sorted(board_refs - seen, key=ref_key)
        extra = sorted((seen - offboard_refs) - board_refs, key=ref_key)
        raise ValueError(
            f"BOM coverage differs from PCB; missing={missing}, extra={extra}"
        )
    if pcb_part_count != expected_part_count:
        raise ValueError("exported BOM PCB part count differs from controlled BOM")
    return len(rows), pcb_part_count, smt_refs, holds


def check_cpl(board, smt_refs):
    rows = read_csv(FAB / "ecocell-ocean-cpl.csv")
    if not rows or not CPL_FIELDS.issubset(rows[0]):
        raise ValueError("CPL missing expected KiCad CSV columns")
    refs = [row["Ref"].strip().strip('"') for row in rows]
    if len(refs) != len(set(refs)):
        raise ValueError("CPL contains duplicate references")
    expected = expected_cpl_refs(board)
    actual = set(refs)
    if expected != actual:
        raise ValueError(
            "CPL coverage differs from PCB; "
            f"missing={sorted(expected - actual, key=ref_key)}, "
            f"extra={sorted(actual - expected, key=ref_key)}"
        )
    if actual != smt_refs:
        raise ValueError("CPL and controlled BOM SMT reference sets differ")
    for row in rows:
        try:
            float(row["PosX"])
            float(row["PosY"])
            float(row["Rot"])
        except ValueError as exc:
            raise ValueError(f"invalid numeric CPL field for {row['Ref']}") from exc
        if row["Side"] not in {"top", "bottom"}:
            raise ValueError(f"invalid CPL side for {row['Ref']}: {row['Side']}")
    return len(rows)


def check_manifest_and_zip():
    manifest = FAB / "MANIFEST.sha256"
    lines = manifest.read_text(encoding="utf-8").splitlines()
    payload = [line for line in lines if line and not line.startswith("#")]
    if not payload:
        raise ValueError("manifest has no aggregate checksum")
    expected_aggregate = payload[0].strip()
    entries = {}
    for line in payload[1:]:
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if not match:
            raise ValueError(f"invalid manifest row: {line}")
        digest, name = match.groups()
        if name in entries:
            raise ValueError(f"duplicate manifest path: {name}")
        entries[name] = digest

    files = {
        path.relative_to(FAB).as_posix(): path
        for path in FAB.rglob("*")
        if path.is_file() and path.name != "MANIFEST.sha256"
    }
    if set(entries) != set(files):
        raise ValueError(
            "manifest coverage differs from fab directory; "
            f"missing={sorted(set(files) - set(entries))}, "
            f"extra={sorted(set(entries) - set(files))}"
        )
    aggregate = hashlib.sha256()
    for name in sorted(files):
        content = files[name].read_bytes()
        if hashlib.sha256(content).hexdigest() != entries[name]:
            raise ValueError(f"file hash mismatch: {name}")
        aggregate.update(name.encode() + b"\0" + content)
    if aggregate.hexdigest() != expected_aggregate:
        raise ValueError("aggregate manifest hash mismatch")

    missing_fab = REQUIRED_FAB - set(files)
    if missing_fab:
        raise ValueError(f"required fabrication files missing: {sorted(missing_fab)}")

    with zipfile.ZipFile(ARCHIVE) as package:
        corrupt = package.testzip()
        if corrupt:
            raise ValueError(f"corrupt ZIP member: {corrupt}")
        members = set(package.namelist())
        expected_members = set(files) | {"MANIFEST.sha256"}
        if members != expected_members:
            raise ValueError(
                "ZIP contents differ from manifest; "
                f"missing={sorted(expected_members - members)}, "
                f"extra={sorted(members - expected_members)}"
            )
        for name, path in files.items():
            if package.read(name) != path.read_bytes():
                raise ValueError(f"ZIP content differs from packaged file: {name}")
        if package.read("MANIFEST.sha256") != manifest.read_bytes():
            raise ValueError("ZIP manifest differs from on-disk manifest")
    return len(files)


def count_open_gates(path):
    text = path.read_text(encoding="utf-8")
    rows = re.findall(
        r"^\|[^|]+\| (?:HARD HOLD|HOLD|OPEN|REVIEW) \|",
        text,
        re.MULTILINE,
    )
    return len(rows)


def check_release_manifest():
    release = ROOT / "hardware/release"
    path = release / "manifest.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    artifacts = data.get("artifacts", {})
    required = {
        "electrical/PRODUCTION-READINESS.md",
        "electrical/ecocell-ocean-bom.csv",
        "electrical/ecocell-ocean-fab.zip",
        "electrical/fab/ecocell-ocean-bom.csv",
        "electrical/fab/assembly/assy-top.svg",
        "electrical/fab/assembly/assy-bottom.svg",
    }
    if not required.issubset(artifacts):
        raise ValueError(
            f"release manifest omits required files: {sorted(required - set(artifacts))}"
        )
    for name, digest in artifacts.items():
        artifact = release / name
        if not artifact.is_file():
            raise ValueError(f"release manifest path is missing: {name}")
        actual = hashlib.sha256(artifact.read_bytes()).hexdigest()[:16]
        if actual != digest:
            raise ValueError(f"release manifest checksum mismatch: {name}")
    return len(artifacts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-production",
        action="store_true",
        help="return failure if the documented production holds are still open",
    )
    args = parser.parse_args()

    board = pcbnew.LoadBoard(str(PCB))
    bom_rows, pcb_parts, smt_refs, holds = check_bom(board)
    cpl_rows = check_cpl(board, smt_refs)
    packaged_files = check_manifest_and_zip()
    release_artifacts = check_release_manifest()

    gates = REL / "PRODUCTION-READINESS.md"
    gate_text = gates.read_text(encoding="utf-8")
    open_gates = count_open_gates(gates)
    superseded = "superseded by v3" in gate_text.lower()
    print(
        f"FAB INTEGRITY PASS: {pcb_parts} PCB BOM parts, {cpl_rows} placements, "
        f"{bom_rows} BOM lines, {packaged_files} ZIP files, "
        f"{release_artifacts} release-manifest entries"
    )
    if superseded:
        print(
            f"PRODUCTION SUPERSEDED: Ocean R0 is rejected for production; "
            f"{len(holds)} BOM rows and {open_gates} readiness gates remain open "
            "because the program is closed, not because it is approved"
        )
    else:
        print(
            f"PRODUCTION HOLD: {len(holds)} BOM rows need review/closure; "
            f"{open_gates} readiness gates remain open"
        )
    for refs, status, notes in holds:
        print(f"{status}: {refs} — {notes}")
    if args.require_production:
        print(
            "Production package is not released; Ocean R0 is rejected/superseded."
            if superseded
            else "Production package is not released.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
