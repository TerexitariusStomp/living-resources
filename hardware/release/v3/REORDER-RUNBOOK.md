# EcoCell v3.2 — controlled reorder runbook

**Status: HOLD. No production, prototype, sale, or field-deployment order is
authorized from this package.** This runbook is the only current ordering
procedure. `REORDER-RUNBOOK-HISTORICAL.md` and the files under
`quote-pack/historical/` are archaeology, not instructions.

The internal first-article scope and exact current hashes are summarized in
`ENGINEERING-ORDER-PACKAGE.md`. That package is prepared for independent
review only; it does not override this HOLD or authorize RFQs or a PO.

## Current controlled inputs

Use only artifacts generated from the same reviewed board revision:

- board: `electrical/ecocell-v3.kicad_pcb`
- schematic: `electrical/ecocell-v3.kicad_sch`
- controlled BOM: `electrical/BOM-CONTROLLED.csv`
- required placement list: `electrical/CPL-REQUIRED.csv`
- generated JLCPCB inputs: `quote-pack/jlcpcb/BOM.csv` and
  `quote-pack/jlcpcb/CPL.csv`
- fabrication archive: `electrical/ecocell-v3-fab.zip`
- release controls: `RELEASE-GATES.md`, `manifest.json`,
  `compliance/MARKET-MATRIX.csv`, and `PRODUCTION-HARDENING-STATE.md`

The current candidate is a bare ESP32-S3FH4R2 + RAK3172-T-9-SM-NI engineering
board. It is not a certified-module sale design. No radio transmission,
production provisioning, customer shipment, or field deployment is approved.

## Machine checks required before an order conversation

All must pass and be recorded with the exact board hash:

```sh
python3 tools/pcb/audit_v3_parity.py
python3 tools/pcb/check_v3_mechanical.py
python3 tools/pcb/export_v3_fab.py
python3 tools/compliance/check_release_v3.py
python3 tools/compliance/check_market_matrix.py hardware/release/v3/compliance/MARKET-MATRIX.csv
python3 tools/compliance/fulfillment_preflight.py --country US
make test
```

`fulfillment_preflight` must currently fail. If it passes, do not treat that
as approval; verify that the gate evidence is real, revision-matched, signed
off by the responsible people, and legally sufficient for the destination.

## Human/external evidence required before any purchase order

1. Independent schematic and layout review of the exact revision, including
   reserved pins, RF keepout/impedance, power integrity, USB/SD/camera
   routing, charger/battery protection, and connector/cable constraints.
2. Supplier DFM/DFT review and written acceptance of the exact Gerber, drill,
   BOM, CPL, surface finish, panelization, assembly scope, and test method.
3. First-article build, powered bring-up, fault disposition, firmware flash,
   calibration, and manufacturing-test limits recorded by serial number.
4. Radio/antenna/grant review, host EMC/RF exposure evidence, battery
   transport/safety evidence, security/update evidence, labels, manuals, and
   market-specific importer/tax/environmental registrations.
5. A non-subsidized repeat-manufacturing quote including hand-fitted parts,
   programming, testing, freight, duties, compliance amortization, and spares.
6. Approved support, warranty, RMA, installation, and field-pilot plans.

## If the gates are ever cleared

Regenerate everything from the final reviewed revision; never reuse a saved
cart, old Gerber ZIP, old BOM/CPL, screenshots, stock counts, or prices. In
the supplier's live review, verify every manufacturer part number, package,
stock state, quantity, rotation, polarity, exposed test/programming access,
surface finish, inspection level, and whether “difficult assembly” rows are
actually selected. Require written pre-production placement confirmation for
U9 and any part without a reliable 3D model.

## Current supplier-specific notes retained as warnings

- MK1 is SPH0641LU4H-1 (C2879853), not T5837.
- J1 is TYPE-C-31-M-12 (C165948), not USB4105-GF-A-120.
- U16 is SHT40-AD1B-R2 (C2909890), not AHT20.
- U_S3 is bare ESP32-S3FH4R2 (C3013940), not a WROOM module.
- U9 is RAK3172-T-9-SM-NI (C19723907), not the previous -I variant.
- Do not “correct” these back to historical parts. Any future substitution
  requires a new ECO, schematic/PCB/BOM/CPL regeneration, and fresh validation.

## Historical material

`REORDER-RUNBOOK-HISTORICAL.md`, `quote-pack/README-HISTORICAL.md`,
`quote-pack/JLCPCB-STANDARD-ORDER-HISTORICAL.md`, and
`quote-pack/historical/` preserve the path that led to the current candidate.
They contain stale carts, stale revisions, account-specific automation notes,
and superseded component selections. Never upload, check out, or copy those
packages into a new order.
