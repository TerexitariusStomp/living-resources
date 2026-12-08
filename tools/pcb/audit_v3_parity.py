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

# Error-level violations are never acceptable.  Warnings must exactly
# match the documented first-article accepted set (see
# PRODUCTION-HARDENING-STATE.md): two inherent silk_edge_clearance items
# on the J1 edge connector and five track_dangling stubs on low-speed
# nets flagged for bring-up review.  Any new warning is a regression.
ACCEPTED_WARNINGS = {
    ("silk_edge_clearance", "J1"): 2,
    ("track_dangling", "SENSOR_3V3"): 1,
    ("track_dangling", "CC2_RD"): 2,
    ("track_dangling", "PDM_CLK"): 1,
    ("track_dangling", "PDM_DATA"): 1,
}

errors = []
warning_counts = {}
for violation in report.get("violations", []):
    severity = violation.get("severity", "")
    if severity == "error":
        errors.append(violation)
        continue
    key = None
    if violation.get("type") == "silk_edge_clearance":
        for item in violation.get("items", []):
            if " of J1 " in item.get("description", ""):
                key = ("silk_edge_clearance", "J1")
    elif violation.get("type") == "track_dangling":
        for item in violation.get("items", []):
            desc = item.get("description", "")
            if "Track [" in desc:
                net = desc.split("Track [", 1)[1].split("]", 1)[0]
                key = ("track_dangling", net)
    warning_counts[key] = warning_counts.get(key, 0) + 1

if errors:
    fail(f"physical DRC has {len(errors)} error-level violation(s)")

extra = {k: v for k, v in warning_counts.items()
         if ACCEPTED_WARNINGS.get(k, 0) < v}
unknown = {k: v for k, v in warning_counts.items()
           if k not in ACCEPTED_WARNINGS}
missing = {k: v for k, v in ACCEPTED_WARNINGS.items()
           if warning_counts.get(k, 0) != v}
if extra or unknown:
    fail(f"warning regression beyond accepted set: extra={extra} "
         f"unknown={unknown}")
if missing:
    # Accepted warnings disappearing is not a failure — it means the
    # underlying cleanup landed — but the set must not partially drift.
    drift = {k for k in missing if warning_counts.get(k, 0) not in (0, v)}
    if drift:
        fail(f"accepted-warning drift: {drift}; update the audit after "
             "reviewing the change")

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
