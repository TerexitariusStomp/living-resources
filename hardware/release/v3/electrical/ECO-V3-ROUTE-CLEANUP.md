<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# ECO — v3 route and library cleanup

Status: **implemented in the engineering candidate**. This repository-side
ECO removes newly identified CAD warnings and repairs two short PDM joins. It
does not constitute independent design review or physical validation.

## Changes

- Trimmed the free ends of the `SENSOR_3V3` and two `CC2_RD` track runs while
  preserving their connected trunk segments.
- Added 0.12 mm front-copper links across the 0.5887 mm `PDM_CLK` gap and the
  0.2093 mm `PDM_DATA` gap. The existing track widths and endpoint geometry
  were retained.
- Removed the three lower USB connector silkscreen strokes that extended
  beyond the board edge from both the board footprint and its project-library
  source.
- Updated `tools/pcb/gen_v3_sch.py` to generate H1-H4 mounting-hole symbols
  into the project symbol library, avoiding missing-library ERC warnings on
  regeneration.

The guarded, idempotent route/footprint transform is
`tools/pcb/eco_v3_route_cleanup.py`. It uses exact board-item UUIDs and
expected net names; it does not invoke a router or alter release permissions.

## Repository verification

KiCad 10.0.8 reports zero physical DRC violations, zero unconnected items,
zero footprint errors, and schematic ERC with zero errors and warnings.
Schematic/PCB parity is also zero-warning. The fabrication outputs, schematic
PDF, netlist, Specctra export, and partial STEP were regenerated from the
updated sources; the current review hashes are pinned in
`../ENGINEERING-ORDER-PACKAGE.md`. These are CAD checks only; they do not
validate impedance, signal integrity, current capacity, solderability, or
operation on assembled hardware.

The separate advisory layout audit still flags review items: USB connector
pair skew is 4.4 mm before the ESD device and 2.1 mm after it; SYS_3V3
decoupling distance reaches 14.9 mm at U5.84; camera-rail cap distances are
11.1 mm and 17.7 mm; and SDMMC length spread is 10.5 mm. No impedance,
timing, or power-integrity closure is claimed for these results.

## Still blocked

The board remains an engineering candidate. Independent human schematic and
layout review, supplier DFM/DFT acceptance, first-article inspection and
bring-up, measured power/RF/acoustic performance, enclosure qualification,
regulatory evidence, and all commercial release gates remain open. No order
or deployment authorization follows from this ECO.
