#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Add explicit no-pin H1-H4 mounting-hole symbols to the v3 schematic.

This companion to eco_v3_mounting_holes.py keeps KiCad schematic parity clean
without pretending the non-plated holes are electrical parts.  The symbols are
excluded from the BOM but carried on-board, matching the fiducial pattern.

usage: eco_v3_mounting_schematic.py ecocell-v3.kicad_sch
"""

import argparse
import uuid
from pathlib import Path

REFS = ("H1", "H2", "H3", "H4")
ROOT_PATH = "/9fc65fef-1d20-444d-bf4a-466e4dda0bfa"


def library_symbol(reference):
    return f'''		(symbol "gen:{reference}" (pin_numbers (hide yes)) (pin_names (offset 0.508) (hide yes)) (exclude_from_sim no) (in_bom no) (on_board yes)
			(property "Reference" "{reference}" (at 0 10.16 0) (effects (font (size 1.27 1.27))))
			(property "Value" "M2.5 NPTH" (at 0 7.62 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "MountingHole:MountingHole_2.7mm" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "{reference}_0_1"
				(rectangle (start -43.18 0) (end 43.18 0) (stroke (width 0.254) (type default)) (fill (type background)))
			)
			(symbol "{reference}_1_1"
			)
		)
'''


def symbol_instance(reference, x, y):
    object_uuid = uuid.uuid5(
        uuid.NAMESPACE_URL, f"ecocell-v3-mounting-{reference}-symbol"
    )
    return f'''	(symbol (lib_id "gen:{reference}") (at {x} {y} 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board yes) (dnp no)
		(uuid "{object_uuid}")
		(property "Reference" "{reference}" (at {x} {y + 10.16} 0) (effects (font (size 1.27 1.27))))
		(property "Value" "M2.5 NPTH" (at {x} {y + 7.62} 0) (effects (font (size 1.27 1.27))))
		(property "Footprint" "MountingHole:MountingHole_2.7mm" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Datasheet" "~" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(instances (project "ecocell-v3" (path "{ROOT_PATH}" (reference "{reference}") (unit 1))))
	)
'''


def apply_eco(path):
    text = path.read_text(encoding="utf-8")
    missing = [ref for ref in REFS if f'"Reference" "{ref}"' not in text]
    if not missing:
        print("mounting-hole schematic symbols already present")
        return

    marker = "\n\t)\n\t(symbol"
    index = text.find(marker)
    if index < 0:
        raise SystemExit("FAIL: cannot locate lib_symbols end")
    library_insert = "".join(library_symbol(ref) for ref in missing)
    text = text[:index] + "\n" + library_insert.rstrip("\n") + text[index:]

    instance_insert = "".join(
        symbol_instance(ref, x, 3906.8)
        for ref, x in zip(missing, (101.6, 304.8, 508.0, 711.2))
    )
    sheet_marker = "\n\t(sheet_instances"
    index = text.find(sheet_marker)
    if index < 0:
        raise SystemExit("FAIL: cannot locate sheet_instances")
    text = text[:index] + instance_insert + text[index:]
    path.write_text(text, encoding="utf-8")
    print("added schematic symbols:", ",".join(missing))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schematic", type=Path)
    args = parser.parse_args()
    apply_eco(args.schematic)


if __name__ == "__main__":
    main()
