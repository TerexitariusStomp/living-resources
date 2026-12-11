#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Verify the firmware adopted-OSS inventory and license posture."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / "firmware/ADOPTED-OSS.md"

APPROVED = {"Apache-2.0", "BSD-3-Clause", "BSD-2-Clause", "MIT"}
REQUIRED_COMPONENTS = [
    "STM32CubeU5 HAL/LL",
    "CMSIS",
    "ESP-IDF",
    "esp32-camera",
    "FatFs",
]
EXCLUDED_TERMS = ["USBPD", "TouchSensing"]


def main() -> int:
    text = INVENTORY.read_text(encoding="utf-8") if INVENTORY.is_file() else ""
    if not text:
        print("FAIL: firmware/ADOPTED-OSS.md missing")
        return 1
    failures = []
    for comp in REQUIRED_COMPONENTS:
        if comp not in text:
            failures.append(f"inventory missing required component: {comp}")
    # no adopted table row may carry a non-approved license
    in_table = False
    for line in text.splitlines():
        if line.startswith("|---"):
            in_table = True
            continue
        if not in_table or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3 or cells[0] in ("component", ""):
            continue
        lic = cells[2]
        if lic.startswith("permissive"):
            continue  # FatFs BSD-equivalent, documented
        if lic not in APPROVED and "Apache" not in lic and "BSD" not in lic:
            failures.append(f"{cells[0]} carries non-approved license: {lic}")
    # the exclusion section must name the proprietary middleware
    for term in EXCLUDED_TERMS:
        if term not in text:
            failures.append(f"exclusion section missing {term}")
    # custom-vs-adopted ratio report (informational)
    custom_roots = [
        ROOT / "firmware/u5/src",
        ROOT / "firmware/s3/src",
        ROOT / "firmware/common/c",
    ]
    custom = sum(
        len(p.read_text(errors="replace").splitlines())
        for root in custom_roots
        for p in root.glob("*.[ch]")
    )
    fatfs = ROOT / "firmware/u5/third_party/fatfs"
    adopted = sum(
        len(p.read_text(errors="replace").splitlines())
        for p in fatfs.glob("**/*.[ch]")
    ) if fatfs.is_dir() else 0
    print(f"first-party glue/domain lines: {custom}; vendored-adopted lines counted: {adopted}+ "
          "(HAL/IDF/esp32-camera are external and dominate the build)")
    # The project's <=5%-custom rule cannot be ratio-enforced in-repo because
    # HAL/IDF/esp32-camera are external, which makes any in-repo ratio
    # meaningless. The honest enforceable proxy is an absolute cap: the
    # firmware is thin orchestration over adopted stacks, and bespoke growth
    # beyond this ceiling is a design conversation, not a silent slip.
    cap = 6000
    if custom > cap:
        failures.append(
            f"first-party firmware LOC {custom} exceeds the {cap}-line "
            "bespoke ceiling; adopt OSS or justify a raise in ADOPTED-OSS.md"
        )
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print("license inventory check passed: all adopted components approved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
