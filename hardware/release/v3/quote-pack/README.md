<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell v3 quote package

**Status: engineering-only. No production, sale, or field-deployment order is
authorized.** The current board is a v3.2 engineering candidate, not a
production-released design. A clean package check is not supplier approval or
evidence of first-article performance.

## Current source of truth

- Board and schematic: `../electrical/ecocell-v3.kicad_pcb` and
  `../electrical/ecocell-v3.kicad_sch`.
- Purchase BOM: `../electrical/BOM-CONTROLLED.csv`.
- Required assembly positions: `../electrical/CPL-REQUIRED.csv`.
- Generated JLC quote inputs: `jlcpcb/BOM.csv` and `jlcpcb/CPL.csv`.
- Release state and hard blockers: `../RELEASE-GATES.md`,
  `../PRODUCTION-HARDENING-STATE.md`, and `../manifest.json`.

The current candidate has a bare ESP32-S3FH4R2, which is explicitly
engineering-only; its RF path is not a pre-certified module implementation.
Do not use historical WROOM-module assumptions or historical RAK variant
selections when preparing an order.

## Required before any order

1. Close every engineering, compliance, and commercial gate in
   `../RELEASE-GATES.md` with revision-specific evidence.
2. Obtain independent schematic/layout and supplier DFM/DFT review.
3. Re-export all fabrication, BOM, and CPL outputs from the exact reviewed
   board revision; compare hashes and validate the supplier's live part
   matcher, package selection, stock, placement rotations, and quantities.
4. Obtain an accepted repeat-manufacturing quote that includes all
   hand-fitted parts, programming, testing, freight, duties, and compliance
   amortization.
5. Confirm that the destination market is enabled in both the release
   manifest and `compliance/MARKET-MATRIX.csv`.

No stock, price, lead-time, or supplier acceptance in the historical files is
current evidence. Do not treat promotional pricing or a saved cart as a
repeatable production quote.

## Historical material

`README-HISTORICAL.md`, `JLCPCB-STANDARD-ORDER-HISTORICAL.md`, and the
archived vendor-specific quote files under `historical/` are retained for
engineering archaeology only. They include stale revisions and quote
assumptions; never upload or check out those packages. Regenerate from the
reviewed current board after the gates permit an order.

The only active supplier-input files in this directory are
`jlcpcb/BOM.csv` and `jlcpcb/CPL.csv`. The Gerber ZIP formerly stored here
was stale and has been preserved under `historical/jlcpcb/`; the current
fabrication archive is `../electrical/ecocell-v3-fab.zip`. Neither the
current BOM/CPL nor the fabrication archive is an order authorization.
