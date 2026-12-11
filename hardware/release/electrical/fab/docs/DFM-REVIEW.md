<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# DFM self-review — ecocell-ocean R0


> **Ocean R0 disposition:** rejected for production and superseded by v3.
> This document is retained for historical/reference use only. It is not
> authorization to fabricate, assemble, charge, deploy, or sell Ocean R0.

Board rules extracted from `ecocell-ocean.kicad_pcb` and checked against
published capabilities of the two candidate fabs (Seeed Fusion 4-layer
standard; JLCPCB JLC04161H-7628 class). **Self-review only** — the fab
would have required confirmation against their current spec. That review is
not being pursued because R0 production is rejected/superseded.

## Board parameters vs fab capability

| Parameter | Board | Seeed Fusion std | JLCPCB std 4L | Verdict |
|---|---|---|---|---|
| Layers / stack-up | 4 (F.Cu/GND/+3V3/B.Cu) | 1–16 | 4 | OK |
| Board size | 120 × 90 mm | ≤450×500 | ≤400×500 | OK |
| Min track width | 0.25 mm | ≥0.10 mm | ≥0.09 mm | OK |
| Min clearance | ~0.2 mm (netclass) | ≥0.10 mm | ≥0.09 mm | OK — confirm in Gerber |
| Min via | 0.5 mm OD / 0.3 mm drill (0.6/0.3 typical; all through — no blind/buried) | 0.45/0.25 | 0.45/0.15 | Supplier confirmation required for 0.10 mm annular ring vias |
| Min PTH drill | 0.3 mm | ≥0.2 mm | ≥0.2 mm | OK |
| Max PTH drill | 3.2 mm (mounts) | ≤6.3 | ≤6.3 | OK |
| Min annular ring (PTH) | 0.15 mm | ≥0.15 mm | ≥0.13 mm | at limit — call out on order |
| Aspect ratio | ~5.3 (1.6 mm / 0.3 mm) | ≤8:1 | ≤10:1 | OK |
| Surface finish | TBD — spec ENIG or lead-free HASL | ENIG/HASL | ENIG/HASL | decide at PO (ENIG for LGA) |
| Soldermask/silk | green/white assumed | any | any | OK |
| Fiducials | 6× 1 mm/2 mm mask (see FAB-NOTES) — all outside the antenna keepout | standard | standard | OK |

## Assembly-side flags for the assembler

- Two-sided reflow: ICs/connectors top, 0603 passives + LDR bottom.
- Fine-pitch: ADS8681 QFN-16 (0.65), ESP32-S3-WROOM module pads,
  BME280 LGA-8 and BMP390 LGA-10 (0.5 pitch) — nearest fiducials FID2/FID5 (111,14) and
  FID3/FID6 (62,66)/(100,66); assembler should confirm vision against
  their machine.
- Molex 104031-0811 is a surface-mount connector with a manufacturer-listed
  lead-free reflow process (up to 260 °C, three cycles). Use the current
  Molex land pattern and confirm paste apertures and shell retention with
  the assembler; do not treat it as paste-in-hole.
- Confirm current moisture-sensitivity level and floor-life handling for
  each Bosch sensor from the exact supplier labels and manufacturer data;
  do not infer the handling class from the footprint.
- TP4056-42-ESOP8 package geometry is checked against Top Power Rev 2.4:
  1.27 mm lead pitch and the board's rotated 3.81 × 2.41 mm GND thermal
  land containing four vias correspond to the 3.50 × 2.14 mm package
  exposed pad. The larger land is intentional. The supplier must still
  approve its paste aperture/stencil and thermal path; the reduced
  approximately 0.196 A programmed charge rate is still not thermally
  qualified.
- Electrical hold: Top Power pin 8 is active-high `CE`. The original PCB
  connected `U_CHG.8` to GND; the current ECO revision routes it to charger
  `VIN`/`VCC` and the updated pad/net map, DRC, ERC, and parity checks pass.
  Do not assemble or use the onboard charging path until independent layout
  review, CM acceptance, and first-article charging safety tests pass.
- Fiducial pads are excluded from the current CPL. Confirm that the
  assembler's optical fiducial workflow accepts the board's actual
  locations and does not expect placement rows for bare fiducial pads.
- The CPL contains negative Y coordinates in KiCad's board coordinate
  system. Its origin, side, rotation, and bottom-view convention have not
  been verified in a supplier placement preview; do not transform it by
  hand.

## Historical unverified items (not being pursued for R0)

- Supplier DFM sign-off on actual Gerbers (this review is self-serve).
- BOM lifecycle/stock at distributor of record.
- CPL origin/rotation convention vs assembler pick file.
- Second-reviewer signoff per ECO procedure.
- Historical BOM rows for EOL microphone sourcing, power-stage sizing,
  capacitor bias, charger/regulator thermals, LDR sourcing, and the off-board
  pump diode are marked SUPERSEDED. The underlying objections remain valid
  audit evidence. See `electrical/PRODUCTION-READINESS.md`.
- KiCad's normal project rules ignore selected geometry checks. A
  temporary all-rules audit found 84 track-endpoint-not-centered-on-via
  warnings; automated endpoint snapping introduced real clearance errors,
  so no blind geometry changes were accepted.
