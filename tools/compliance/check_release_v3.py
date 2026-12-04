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
    "electrical/SCHEMATIC-INTERFACE.md", "electrical/PIN-MAP.csv",
    "electrical/POWER-BUDGET.csv",
    "electrical/NETLIST-REQUIREMENTS.csv", "electrical/PCB-CONSTRAINTS.md",
    "electrical/DFM.md", "electrical/TEST-POINTS.csv",
    "electrical/ecocell-v3.kicad_sch", "electrical/ecocell-v3.kicad_pcb",
    "electrical/ecocell-v3.kicad_pro", "electrical/ecocell-v3.net",
    "electrical/ecocell-v3-schematic.pdf", "electrical/drc-report.txt",
    "electrical/ecocell-v3.dsn", "electrical/ecocell-v3.ses",
    "electrical/ecocell-v3-cpl.csv",
    "electrical/fab/ecocell-v3-F_Cu.gtl", "electrical/fab/ecocell-v3-B_Cu.gbl",
    "electrical/fab/ecocell-v3-F_Mask.gts", "electrical/fab/ecocell-v3-B_Mask.gbs",
    "electrical/fab/ecocell-v3-F_Silkscreen.gto",
    "electrical/fab/ecocell-v3-B_Silkscreen.gbo",
    "electrical/fab/ecocell-v3-F_Paste.gtp", "electrical/fab/ecocell-v3-B_Paste.gbp",
    "electrical/fab/ecocell-v3-Edge_Cuts.gm1", "electrical/fab/ecocell-v3.drl",
    "electrical/ecocell-v3-fab.zip", "electrical/erc-report.txt",
    "mechanical/ecocell-v3-board.step",
    "mechanical/KIT-BOM.csv", "mechanical/ENCLOSURE-REQUIREMENTS.md",
    "mechanical/INSTALL-INTERFACE.md", "mechanical/SEALING-PROCEDURE.md",
]
REQUIRED_BOM_TERMS = {
    "STM32U575ZGT6", "ESP32-S3FH4R2", "RAK3172-T-9-SM-NI",
    "CN3165", "TPS63802DLAR", "XB8089AF", "LM66100DCKR",
    "T5837", "SHT40", "HP203B", "BH1730FVC", "ATGM332D-6N-74",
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
    bom_path = root / "electrical/BOM-DRAFT.csv"
    if bom_path.is_file():
        with bom_path.open(newline="") as f:
            rows = list(csv.DictReader(f))
        text = "\n".join(",".join(str(v or "") for v in row.values()) for row in rows)
        for term in REQUIRED_BOM_TERMS:
            if term not in text:
                errors.append(f"BOM missing {term}")
        statuses = {row.get("Status", "") for row in rows}
        if "released" in statuses:
            errors.append("draft BOM cannot contain released rows")
    drc_path = root / "electrical/drc-report.txt"
    if drc_path.is_file() and "Found 0 DRC violations" not in drc_path.read_text():
        errors.append("DRC report is not clean")
    net_path = root / "electrical/ecocell-v3.net"
    if net_path.is_file():
        net = net_path.read_text()
        for ref in ("U5", "U_S3", "U_LORA", "U_CHG", "U_PWR", "U_BPROT"):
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
