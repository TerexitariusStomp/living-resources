# SPDX-License-Identifier: AGPL-3.0-or-later
"""Assert the EcoCell v3 schematic/PCB parity check stays clean.

The board once carried 156 warning-level NC/pad-mapping parity
differences, dispositioned row-by-row in PARITY-DISPOSITIONS.csv.  The
schematic now documents every no-connect pin (KiCad native
``unconnected-(REF-Name-PadN)`` nets on the board), so parity is
expected to be completely clean.  Any new warning is a regression and
fails this audit instead of being dispositioned.
"""

import csv
import json
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
ELEC = os.path.join(ROOT, "hardware", "release", "v3", "electrical")
PCB = os.path.join(ELEC, "ecocell-v3.kicad_pcb")
OUT = os.path.join(ELEC, "PARITY-DISPOSITIONS.csv")


def fail(message):
    raise SystemExit(message)


with tempfile.TemporaryDirectory(prefix="ecocell-parity-") as temp:
    report_path = os.path.join(temp, "drc.json")
    result = subprocess.run([
        "kicad-cli", "pcb", "drc", PCB, "--severity-all",
        "--schematic-parity", "--format", "json", "-o", report_path,
    ], capture_output=True, text=True)
    if result.returncode:
        fail(result.stderr or result.stdout or "KiCad DRC failed")
    with open(report_path, encoding="utf-8") as report_file:
        report = json.load(report_file)

if report.get("unconnected_items"):
    fail("physical DRC must be clean before parity is audited")

violations = report.get("violations", [])
if violations:
    counts = {}
    for violation in violations:
        key = (violation.get("severity", ""), violation.get("type", "unknown"))
        counts[key] = counts.get(key, 0) + 1
    fail(f"physical DRC must have zero violations; found {counts}")

rows = []
for violation in report.get("schematic_parity", []):
    item = violation["items"][0]
    rows.append([
        violation.get("type", ""), violation.get("severity", ""),
        violation["description"], item["description"],
    ])

with open(OUT, "w", newline="", encoding="utf-8") as output:
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow([
        "Type", "Severity", "KiCad diagnostic", "KiCad item",
    ])
    writer.writerows(rows)

if rows:
    fail(f"parity regression: {len(rows)} unexpected warning(s); "
         f"see {OUT}")

print(f"parity audit clean: 0 warnings -> {OUT}")
