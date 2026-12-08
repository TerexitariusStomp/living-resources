# SPDX-License-Identifier: AGPL-3.0-or-later
"""Validate the repository-side v3 release package boundary."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REL = ROOT / "hardware/release/v3"

REQUIRED_FILES = [
    "README.md", "PRODUCT.md", "RELEASE-GATES.md", "QUALITY.md",
    "SUPPORT.md", "QUICKSTART.md", "FIELD-MANUAL.md", "SAFETY.md",
    "DATA.md", "manifest.json",
    "compliance/MARKET-MATRIX.csv", "compliance/RADIO-INTEGRATION.md",
    "compliance/TECH-FILE-INDEX.md", "compliance/SECURITY.md",
    "compliance/BATTERY.md", "compliance/PRIVACY.md", "compliance/EXPORT.md",
    "electrical/BOM-DRAFT.csv", "electrical/CPL-REQUIRED.csv",
    "electrical/BOM-CONTROLLED.csv",
    "quote-pack/jlcpcb/BOM.csv", "quote-pack/jlcpcb/CPL.csv",
    "electrical/SCHEMATIC-INTERFACE.md", "electrical/PIN-MAP.csv",
    "electrical/POWER-BUDGET.csv",
    "electrical/NETLIST-REQUIREMENTS.csv", "electrical/PCB-CONSTRAINTS.md",
    "electrical/DFM.md", "electrical/TEST-POINTS.csv",
    "electrical/ecocell-v3.kicad_sch", "electrical/ecocell-v3.kicad_pcb",
    "electrical/ecocell-v3.kicad_pro", "electrical/ecocell-v3.net",
    "electrical/gen.kicad_sym", "electrical/sym-lib-table",
    "electrical/fp-lib-table", "electrical/REFERENCE-MAP.csv",
    "electrical/erc-report.txt",
    "lib.pretty/README.md",
    "lib.pretty/MIC-SMD_7P-L3.5-W2.7_MMICT5837-00-012.kicad_mod",
    "lib.pretty/Knowles_LGA-5_3.5x2.65mm.kicad_mod",
    "lib.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod",
    "lib.pretty/OSC-SMD_10P-L3.2-W2.5-BL_RX8130CE.kicad_mod",
    "lib.pretty/QFN-8_HP203B.kicad_mod",
    "lib.pretty/WIRELM-SMD_ATGM332D-6N-74.kicad_mod",
    "lib.pretty/WSOF-6_L2.6-W1.6-P0.50-BL-EP.kicad_mod",
    "lib.pretty/L_6.3x6.3_H3.kicad_mod",
    "electrical/ecocell-v3-schematic.pdf", "electrical/drc-report.txt",
    "electrical/drc-report-all.txt", "electrical/drc-parity-report-all.txt",
    "electrical/PARITY-DISPOSITIONS.csv",
    "electrical/ecocell-v3.dsn", "electrical/ecocell-v3.ses",
    "electrical/ecocell-v3-cpl.csv",
    "electrical/fab/ecocell-v3-F_Cu.gtl", "electrical/fab/ecocell-v3-B_Cu.gbl",
    "electrical/fab/ecocell-v3-F_Mask.gts", "electrical/fab/ecocell-v3-B_Mask.gbs",
    "electrical/fab/ecocell-v3-F_Silkscreen.gto",
    "electrical/fab/ecocell-v3-B_Silkscreen.gbo",
    "electrical/fab/ecocell-v3-F_Paste.gtp", "electrical/fab/ecocell-v3-B_Paste.gbp",
    "electrical/fab/ecocell-v3-Edge_Cuts.gm1", "electrical/fab/ecocell-v3.drl",
    "electrical/ecocell-v3-fab.zip", "electrical/erc-report.txt",
    "mechanical/ecocell-v3-board.step", "mechanical/step-export.log",
    "mechanical/KIT-BOM.csv", "mechanical/ENCLOSURE-REQUIREMENTS.md",
    "mechanical/INSTALL-INTERFACE.md", "mechanical/SEALING-PROCEDURE.md",
]
REQUIRED_BOM_TERMS = {
    "STM32U575ZGT6", "ESP32-S3FH4R2", "RAK3172-T-9-SM-NI",
    "CN3165", "TPS63802DLAR", "XB8089AF", "LM66100DCKR",
    "SPH0641LU4H-1", "TYPE-C-31-M-12", "SHT40", "HP203B", "BH1730FVC",
    "ATGM332D-6N-74",
}


def check_release(root: Path = REL) -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            errors.append(f"missing {rel}")
    manifest_path = root / "manifest.json"
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text())
        if manifest.get("sale_allowed"):
            errors.append("manifest permits sale before evidence")
        if manifest.get("sale_markets"):
            errors.append("sale_markets must be empty in pre-release")
        if "ESP32-S3FH4R2" not in manifest.get("engineering_only", []):
            errors.append("bare S3 must remain engineering-only")
    bom_path = root / "electrical/BOM-CONTROLLED.csv"
    controlled_refs: set[str] = set()
    if bom_path.is_file():
        with bom_path.open(newline="") as f:
            rows = list(csv.DictReader(f))
        text = "\n".join(",".join(str(v or "") for v in row.values()) for row in rows)
        for term in REQUIRED_BOM_TERMS:
            if term not in text:
                errors.append(f"BOM missing {term}")
        if any(not row.get("LCSC Part #", "").strip() for row in rows):
            errors.append("controlled BOM has an empty LCSC part number")
        controlled_refs = {
            ref.strip()
            for row in rows
            for ref in row.get("Designator", "").split(",")
            if ref.strip()
        }
    jlc_bom = root / "quote-pack/jlcpcb/BOM.csv"
    jlc_cpl = root / "quote-pack/jlcpcb/CPL.csv"
    required_cpl = root / "electrical/CPL-REQUIRED.csv"
    if jlc_bom.is_file() and jlc_cpl.is_file():
        with jlc_bom.open(newline="") as f:
            bom_rows = list(csv.DictReader(f))
        with jlc_cpl.open(newline="") as f:
            cpl_rows = list(csv.DictReader(f))
        bom_refs = {
            ref.strip()
            for row in bom_rows
            for ref in row.get("Designator", "").split(",")
            if ref.strip()
        }
        cpl_refs = {row.get("Designator", "").strip() for row in cpl_rows}
        if any(not row.get("LCSC Part #", "").strip() for row in bom_rows):
            errors.append("JLCPCB BOM has an empty LCSC part number")
        jlc_refs = {
            ref.strip()
            for row in bom_rows
            for ref in row.get("Designator", "").split(",")
            if ref.strip()
        }
        if controlled_refs and controlled_refs != jlc_refs:
            errors.append("controlled BOM and JLCPCB BOM designators differ")
        if cpl_refs - bom_refs:
            errors.append("CPL contains a designator missing from JLCPCB BOM")
        if {"C42", "C43"} & (bom_refs | cpl_refs):
            errors.append("DNP RF-tuning capacitors must be absent from BOM/CPL")
        if required_cpl.is_file():
            with required_cpl.open(newline="") as f:
                required_rows = list(csv.DictReader(f))
            required_refs = {
                row.get("Ref", "").strip()
                for row in required_rows
                if row.get("Ref", "").strip()
            }
            if required_refs != cpl_refs:
                errors.append("required placement list and JLCPCB CPL designators differ")
    drc_path = root / "electrical/drc-report.txt"
    if drc_path.is_file() and "Found 0 DRC violations" not in drc_path.read_text():
        errors.append("DRC report is not clean")
    net_path = root / "electrical/ecocell-v3.net"
    if net_path.is_file():
        net = net_path.read_text()
        ref_map = root / "electrical/REFERENCE-MAP.csv"
        required_refs = {"U5", "U_S3"}
        if ref_map.is_file():
            with ref_map.open(newline="") as f:
                required_refs.update(
                    row.get("Reference", "").strip()
                    for row in csv.DictReader(f)
                    if row.get("Reference", "").strip()
                )
        for ref in required_refs:
            if f'(ref "{ref}")' not in net:
                errors.append(f"netlist missing {ref}")
    return errors


def main() -> int:
    errors = check_release()
    for error in errors:
        print(f"v3-release: {error}")
    if errors:
        return 1
    print("v3-release: repository-side package boundary complete; physical evidence still blocked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
