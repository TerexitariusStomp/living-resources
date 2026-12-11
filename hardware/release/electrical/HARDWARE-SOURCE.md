<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell Ocean Electrical Source

## Authority and generated files

`ecocell-ocean.kicad_pcb` is the released as-built source of pad numbers,
pad nets, component values, and footprints. The old schematic/netlist
generator was truncated and its output did not match the repaired board.

`ecocell-ocean.kicad_sch` is a generated connectivity schematic: each PCB
footprint is represented by a generic symbol whose numbered pins carry the
board's net labels. It uses standard KiCad reference designators for
annotation; the hidden `PCB_REF` field preserves each PCB designator for
parity checks and cross-reference. This makes the released pin/net map
inspectable and machine-verifiable, but it is not a human-authored
component-level circuit schematic and should not be used to make design
changes independently of the PCB.

Generate and verify the derived files after changing the released PCB:

```sh
python3 tools/pcb/gen_ocean_sch.py
kicad-cli sch export netlist --format kicadsexpr \
  -o hardware/release/electrical/ecocell-ocean.net \
  hardware/release/electrical/ecocell-ocean.kicad_sch
python3 tools/pcb/check_ocean_schematic.py
```

After the parity check, `python3 tools/pcb/export_fab.py` regenerates the
Gerbers, drills, centroid file, BOM, manifest, and release ZIP from the same
PCB.

The parity checker compares all connected component pads, values, and
footprint links. It ignores pads explicitly marked no-connect in the
generated schematic and excludes fiducials and unreferenced mechanical
footprints from the component comparison.

`tools/pcb/gen_ocean_pcb.py` is a legacy pre-route layout prototype
generator. It refuses to run unless `ECONODE_ALLOW_LEGACY_LAYOUT=1` is set,
and its output is isolated as `ecocell-ocean-layout-prototype.kicad_pcb`;
it must never overwrite the released routed board.

## Critical pin-level finding

Top Power TP4056-42-ESOP8 pin 8 is the active-high `CE` input. The original
released PCB mapped `U_CHG.8` to `GND`, which forced the charger into
shutdown; normal DRC/ERC and PCB/schematic parity did not detect this
because the board and generated schematic agreed with each other. The
current ECO revision corrects the copper: `U_CHG.8` and `U_CHG.4` are both
on `VIN`, with a DRC-clean outer-layer route implemented by
`tools/pcb/eco_tp4056_ce.py`. Do not charge from `J_PWR` or attempt charger
qualification until the updated pad/net map is independently checked and the
first-article charger, TEMP, pack-protection, current, and thermal holds in
`PRODUCTION-READINESS.md` are closed.

## Remaining engineering limitation

The generated schematic proves PCB/netlist parity, not datasheet-level
electrical correctness or system operation. A maintained symbol-level
design schematic and physical bench validation remain required before
production sign-off. See `BRING-UP.md` and `ECO-DEBUG-ACCESS.md` for the
service programming procedure and staged electrical test plan.

The project's standard DRC configuration ignores missing-courtyard,
track-endpoint-centering, footprint-filter/type, and tuning-profile checks.
An isolated audit promoted those checks to warnings and found 84
track-endpoint-not-centered-on-via warnings; the other promoted checks had
no findings. Mechanically snapping those endpoints caused new clearance
violations on existing routed nets, so the release copper was left unchanged.
The configured DRC result is zero violations and zero unconnected items,
but these geometry warnings remain a disclosed limitation.
