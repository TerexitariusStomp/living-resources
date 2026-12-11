<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Fabrication notes — ecocell-ocean


> **Ocean R0 disposition:** rejected for production and superseded by v3.
> This document is retained for historical/reference use only. It is not
> authorization to fabricate, assemble, charge, deploy, or sell Ocean R0.

Stack-up, drill, and process notes for the ocean node PCB. This is the
document a fab's CAM engineer reads first; pair it with the Gerber/drill
package once exported.

## Board

| Item | Spec |
|---|---|
| Dimensions | 120 mm × 90 mm rectangular |
| Layer count | 4 |
| Copper stack | F.Cu signal · In1.Cu = GND pour · In2.Cu = +3V3 pour · B.Cu signal+GND pour |
| Min track | 0.25 mm routes (0.15 mm rule floor) |
| Min clearance | 0.2 mm copper-to-copper |
| Vias | Through only — no blind/buried. 0.6 mm pad / 0.3 mm drill typical; four U_EXP-pocket junction vias are 0.5/0.3 (0.1 mm annular — written supplier acceptance required) |
| Copper-to-edge | ≥0.5 mm |
| Min drilled hole | 0.2 mm (WROOM-1 thermal PTHs — confirm fab supports 0.2 mech or laser) |
| Hole-to-hole edge | ≥0.2 mm |
| Solder mask web | ≥0.1 mm |
| Mounting holes | 4 × M3, corners, plated=no, keep-out annulus |

## Material call-out (prototype default)

- FR-4 Tg150, 1.6 mm finished thickness, ±10 %
- Copper: 1 oz outer, 0.5 oz inner (35/17 µm) — the inner pours are
  DC-power rails, not RF return planes; 0.5 oz is fine
- Solder mask: green, LPI
- Silkscreen: white, both sides
- Surface finish: HASL lead-free (prototype); ENIG preferred for the
  LGA-8 environmental sensors at production
- Impedance: none controlled — LoRa antenna feed is a short 50 Ω
  reference trace; keep ground under it uninterrupted

## Special notes for CAM

- **ESP32-S3-WROOM-1 antenna keepout** (all-layer keepout under the
  module's PCB antenna, front-left area): no copper of any net on any
  layer. Verify the keepout zone survived Gerber conversion — the board
  will not certify if copper leaks under the antenna.
- **Test points** are bare 1.5 mm pads — include in testpoint report for
  the bed-of-nails fixture (see `TEST-PLAN.md`).
- **Panelization**: none for R0; ship as singletons.
- **Fiducials**: placed — 1 mm pad / 2 mm mask, three per populated
  side, all clear of the U_MCU antenna keepout: FID1/FID4 lower-left
  (10,78), FID2/FID5 upper-right (111,14), FID3 top (62,66) + FID6
  bottom (100,66) in mid-board copper pockets. Pads sit inside the
  copper pours — the zones refill with the pad's 0.6 mm local
  clearance, so verify the Gerber pour cutouts around each fiducial
  are open, not bridged.

## Assembly-side notes

- Two-sided SMD: all ICs/connectors top; 0603 passives + LDR bottom.
- PTH: JST XH and 2.54 mm headers, wave or hand solder.
- The microSD connector (J_SD, Molex 104031-0811) is surface-mount and
  specified for lead-free reflow up to 260 °C for three cycles. Use the
  current Molex land-pattern/paste guidance and confirm shell retention
  with the assembler.
- BME280 is an 8-pad LGA; BMP390 is a 10-pad LGA. Confirm moisture
  sensitivity and floor-life handling from the exact part supplier labels
  and manufacturer data; bake only as specified for the received lot.

## CPL convention

`ecocell-ocean-cpl.csv` is emitted by KiCad in mm using the board's current
coordinate system; negative Y coordinates are present. It is not a
supplier-normalized placement file. Side and rotation are taken directly
from KiCad, and the correct origin, bottom-side orientation, and rotation
convention must be confirmed in the assembler's preview before ordering.
Fiducials are bare board pads and are excluded from this CPL. Do not
manually shift, invert, or mirror the file without an ECO and a verified
supplier preview.
