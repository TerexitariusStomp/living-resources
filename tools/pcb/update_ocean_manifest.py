#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Refresh the Ocean R0 release manifest after regenerating release artifacts."""

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RELEASE = ROOT / "hardware/release"
MANIFEST = RELEASE / "manifest.json"
ADDITIONAL_ARTIFACTS = {
    "electrical/BRING-UP.md",
    "electrical/ECO-DEBUG-ACCESS.md",
    "electrical/ECO-TP4056-CE.md",
    "electrical/ECO-TP4056-TEMP.md",
    "electrical/HARDWARE-SOURCE.md",
    "electrical/PRODUCTION-READINESS.md",
    "electrical/ecocell-ocean-fab.zip",
    "electrical/fab/ecocell-ocean-bom.csv",
    "electrical/fab/assembly/assy-top.svg",
    "electrical/fab/assembly/assy-bottom.svg",
    "electrical/fab/docs/ASSEMBLY-NOTES.md",
    "electrical/fab/docs/BOM-LIFECYCLE.md",
    "electrical/fab/docs/BRING-UP.md",
    "electrical/fab/docs/DFM-REVIEW.md",
    "electrical/fab/docs/ECO-DEBUG-ACCESS.md",
    "electrical/fab/docs/ECO-TP4056-CE.md",
    "electrical/fab/docs/ECO-TP4056-TEMP.md",
    "electrical/fab/docs/FAB-NOTES.md",
    "electrical/fab/docs/HARNESS.md",
    "electrical/fab/docs/PRODUCTION-READINESS.md",
    "electrical/fab/docs/TEST-PLAN.md",
    "electrical/fab/docs/UNIT-TRAVELER.md",
    "electrical/fp-lib-table",
    "electrical/gen.kicad_sym",
    "electrical/sym-lib-table",
}


def main():
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    artifact_names = set(data.get("artifacts", {})) | ADDITIONAL_ARTIFACTS
    artifacts = {}
    for name in sorted(artifact_names):
        path = RELEASE / name
        if not path.is_file():
            raise SystemExit(f"release artifact is missing: {path}")
        artifacts[name] = hashlib.sha256(path.read_bytes()).hexdigest()[:16]

    data["level"] = "R0-reference-rejected"
    data["note"] = (
        "Engineering prototype/reference package only; Ocean R0 production is "
        "rejected and superseded by v3. Configured PCB DRC/ERC and schematic "
        "parity pass, but this is not production approval. See "
        "electrical/PRODUCTION-READINESS.md and electrical/OCEAN-R0-DISPOSITION.md."
    )
    data["hash_algorithm"] = "sha256 truncated to first 16 hex characters"
    data["generators"] = {
        "schematic": "tools/pcb/gen_ocean_sch.py",
        "pcb_source": "electrical/ecocell-ocean.kicad_pcb (authoritative routed board)",
        "fabrication": "tools/pcb/export_fab.py",
        "bom_check": "tools/pcb/export_bom.py",
        "parity_check": "tools/pcb/check_ocean_schematic.py",
        "legacy_layout_prototype": "tools/pcb/gen_ocean_pcb.py (guarded; never release source)",
    }
    data["artifacts"] = artifacts
    MANIFEST.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"Updated {len(artifacts)} artifact checksums in {MANIFEST}")


if __name__ == "__main__":
    main()
