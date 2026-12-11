<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# ECO-V3-MOUNTING-HOLES — PCBA mounting-hole correction

Status: **ROUTED / engineering-candidate package regenerated**. This closes a
repository-side mechanical-interface defect. It is not independent layout
approval, first-article evidence, production approval, or authorization for a
sale/field-deployment order.

## Problem

The land adapter plate and water sled both specified M2.5 standoffs through a
four-hole PCBA pattern, but the released v3 PCB contained no mounting holes.
The CAD hole pattern was additionally a rectangular assumption that did not
come from the PCB. The land plate acoustic channel also used an unverified
microphone position rather than the actual MK1 bottom-port drill coordinate.

## Implemented correction

Tooling:

- `tools/pcb/eco_v3_mounting_holes.py` — idempotent PCB ECO
- `tools/pcb/eco_v3_mounting_schematic.py` — explicit no-pin schematic symbols
  so parity remains clean

PCB changes:

| item | board coordinate, mm | notes |
|---|---:|---|
| H1 | (40.0, 4.0) | non-plated 2.7 mm M2.5 mounting hole |
| H2 | (80.0, 4.0) | non-plated 2.7 mm M2.5 mounting hole |
| H3 | (4.0, 76.0) | non-plated 2.7 mm M2.5 mounting hole |
| H4 | (106.0, 76.0) | non-plated 2.7 mm M2.5 mounting hole |
| FID1 | moved to (10.0, 76.0) | avoids H3 courtyard overlap |
| FID2 | moved to (100.0, 76.0) | avoids H4 courtyard overlap |

The trapezoidal pattern is intentional: U.FL antenna connectors, USB/edge
connectors, and dense top-edge RF circuitry occupy the historical corner-hole
locations. Use nylon M2.5 hardware; metal hardware is not approved at these
holes because the holes are non-plated and H2 is near a copper-free but
soldermask-covered low-voltage GND route.

Conservative hole-edge clearance measured by the ECO script before zone
refill: H1 6.99 mm, H2 1.34 mm, H3 4.15 mm, H4 4.15 mm. H2 passes the ECO
minimum of 1.20 mm and physical DRC, but remains an independent-layout-review
point.

Mechanical CAD corrections:

- land plate and water sled now use the exact H1-H4 coordinate set above;
- land plate Hammond insert pattern now uses the documented 150.47 × 67.92 mm
  1554H/1554HPL hole pattern rather than the prior unverified 148 × 88 mm
  assumption;
- land plate acoustic channel now targets the actual MK1 board-hole coordinate
  (20.0, 56.77), not the prior placeholder;
- water end-cap groove sizing and O-ring selection corrected separately in
  ENCLOSURE-WATER-DESIGN.md (AS568-238, groove 2.85 mm below nominal cap OD).

## Evidence after regeneration

- physical DRC: 0 violations, 0 unconnected pads
- schematic parity audit: 0 warnings
- drill output includes T5 2.700 mm holes at the four coordinates above
- controlled BOM/CPL unchanged: holes are mechanical PCB features excluded
  from BOM and placement outputs

## Still required

Independent human review of the exact board revision, fabricator DFM review,
first-article measurement of hole position/edge ligament, torque/pull check
with the selected nylon hardware, PCBA/enclosure fit check, vibration review,
and RF review of nearby hardware. Do not use this ECO as evidence that the
enclosure, radio, or product is validated.
