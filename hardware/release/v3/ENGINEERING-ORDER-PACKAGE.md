<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# v3.2 engineering first-article order package

Status: **package assembled for independent review**. RFQ submission and PO
placement are not authorized until the exact package receives independent
review, supplier DFM/DFT acceptance and explicit commercial approval. This is
not a sale configuration, production release, or approval to deploy either
enclosure. The first purchase, if later approved, is five PCBA first articles
only. Bench bring-up and fault disposition precede land/water integration and
pilot quantities.

## Frozen candidate inputs

The hashes below identify this package snapshot. Any change to a source or
generated file requires re-export and a new review/hash manifest.

| artifact | SHA-256 |
|---|---|
| PCB source | `2e365861394d33758c981a05aaadda7f450094b0901edd98a7a8f92f8765d73d` |
| schematic source | `d090afb81d5c230ae0abb79c14495474e9720a9b92c75ac5d5f78cfd7057d4c9` |
| PCBA fabrication ZIP | `a8dff8d2d6278b0638524b3322b6021c29cfcb7ec104595883ae735238a05e1c` |
| controlled JLC-format BOM | `177687f050bf4baed1f6b9346997051c0f2a0e73614814dbee91547f3a3ce79e` |
| controlled JLC-format CPL | `996e38852e68b7ee7d651e81fca6ab94ef56fa64af448fed6c232bae94f260a6` |
| U5 engineering image | `b76e5ae51706d2a0116ee25d04639e3c713dc7cba93df5ede861848e09192483` |
| S3 engineering image | `11085072a2ab884ea5b7f2a298f73a343e2c973f85044778441e37f0c693f578` |

The U5 image is 30,376 bytes; the S3 image is 221,200 bytes. These are
engineering builds for controlled bench bring-up, not production firmware.
Do not provision field credentials or enable radio TX with these images.
Rebuild with `make -C firmware/u5` and the documented ESP-IDF 5.4.1
environment plus `idf.py -C firmware/s3 build`; then run
`python3 tools/pcb/check_v3_mechanical.py` to verify all source, fab, BOM/CPL,
and firmware hashes in this table.

The controlled BOM/CPL describe the bare ESP32-S3FH4R2 + RAK3172-T-9-SM-NI
engineering candidate. They do not establish radio certification, battery
safety, or a saleable SKU. See `electrical/ECO-V3-MOUNTING-HOLES.md` for the
mechanical-hole ECO and clearance evidence. The `mechanical/order-files/`
directory contains quote/fit-check meshes with per-file hashes.

## Order sequence and quote scope

### PO-1 — five PCBA first articles only

Quote exactly five bare PCBAs, using the current fabrication ZIP, BOM and CPL.
Require the assembler to confirm the exact revision, part-number matches,
assembly side/orientation, solderability, inspection method, and acceptance
traveler in writing. No substitution, radio TX, customer provisioning, or
field deployment is authorized. Flash only after incoming inspection and
under a bench traveler; record the exact U5/S3 image hashes above.

This PO may be placed only after independent schematic/layout review and
supplier DFM/DFT acceptance of the exact hashes above. Record the review and
written quote; do not infer approval from this repository's automated checks.

If no independent reviewer is available, the operator may still choose a
risk-accepted **experimental** five-PCBA purchase. That choice is outside the
release process: it is not design approval, not supplier acceptance, and not
authorization to buy or assemble complete nodes. It is defensible only as a
bench-learning purchase with radio TX disabled, no field battery or solar
connection during initial power-up, no enclosure deployment, and no customer,
production, or pilot use. The operator owns the risk that layout, power,
thermal, mechanical, or component defects require rework or a respin.

### PO-2 — complete experimental node kits (land and water)

All mechanical, power, RF, and wet-side selections are now frozen in
`mechanical/COMPLETE-KIT-SELECTIONS.md` with per-item controlled specs in
`mechanical/KIT-BOM.csv`. A risk-accepted experimental purchase may cover
the complete kit for each variant — every selection carries a
validation-on-arrival requirement that the operator can execute without
specialized lab equipment (immersion witness tests, hydrostatic/vacuum
proof, acoustic pink-noise comparison, pinout/voltage metering, supervised
first charge). Ordering everything in parallel is the correct sequencing
for an experimental program because the validation itself requires the
physical parts.

Recommended quantities per complete experimental unit, with spares where
the KIT-BOM carries them: land ×1–2 and water ×1 enclosures, one battery
pack per unit plus one spare, one solar panel per land unit, the full
antenna kit per land unit, and the potting/consumable kit sized for
practice samples — the sacrificial potting qualification in SEL-WET-1
requires spare epoxy and cable before any production cap is potted.

Scope limits that still apply to PO-2 purchases:

- These are experimental units for the operator's own bench/field
  validation. They are not certified, not saleable, not pilot units, and
  carry no ingress, pressure, RF, or battery-safety claim until the
  validation-on-arrival steps are executed and recorded per unit.
- Drill/machine enclosure penetrations only after measuring the physical
  parts: the penetration coordinates are nominal first-article candidates,
  the Hammond insert pattern is unverified, and the camera flex reach is
  unverified.
- Radio TX stays disabled until the operator deliberately accepts
  experimental-use responsibility; certification pairing of antennas
  remains an open compliance gate for anything beyond personal
  experimental use.
- Water first articles are pressure-housing validation units that carry
  the experimental hydrophone head; audio capture firmware does not exist
  yet, and C4D is formally deferred (SEL-C4D-1).
- The water wet-cap cable bores are frozen at 10.0 mm with the SEL-WET-1
  potting process, but production penetrations happen only after the
  sacrificial-sample potting qualification passes.

Integration and validation are bench operations, never field operations;
the per-unit work instruction is `BENCH-INTEGRATION.md` and the minimal
field procedure is `FIELD-MANUAL.md`. Machining, pack assembly, and cable
assemblies are outsourced against the released drawings/specs so parts
arrive ready for the single bench integration session per unit.

For water pressure-shell machining, measure the actual PVC bore and
recalculate cap OD/grooves before machining. State in the quote whether
the machinist can hold the bore finish requirements; the operator performs
the 4.5 bar / 60 minute hydrostatic proof per ENCLOSURE-WATER-DESIGN §7.

## Mechanical sources

- land adapter and water sled: `mechanical/cad/*.scad`
- end-cap dry, proof-test and unconfigured wet variants:
  `mechanical/order-files/*.stl`
- land coordinate candidate: `mechanical/PENETRATION-LAYOUT-LAND.csv`
- per-item procurement status and unresolved inputs:
  `mechanical/KIT-BOM.csv`

The land penetration CSV now carries nominal released coordinates for all
five penetrations per SEL-PEN-1. It is still not a signed machining drawing:
every hole is verified against the physical enclosure, inserts, plate
clearances, and camera flex before drilling. The water cable bores,
potting process, permanent M6 service plug design, and hydrophone head
fabrication spec are frozen in COMPLETE-KIT-SELECTIONS.md; C4D is formally
deferred and must not be ordered.

## Release conditions after first articles

1. Record each PCBA serial, incoming inspection, firmware hash, powered
   bring-up, calibration and fault disposition in the traveler.
2. Verify H1-H4 fit using nylon hardware; the nearest copper-edge clearance
   is H2 at 1.34 mm and remains an independent layout-review point.
3. Verify land board/plate fit, acoustic transfer, empty-housing ingress,
   membrane installation and service cycle.
4. Verify water pipe bore/ovality, cap fit, O-ring squeeze, penetrator
   compatibility and hydrostatic proof before any electronics installation.
5. Close every applicable engineering, compliance and commercial gate in
   `RELEASE-GATES.md` before authorizing the 10-land + 10-water pilot.

Battery, solar, antenna, cable, camera-window, penetration, potting, and
service-plug selections are now frozen as experimental engineering specs.
What remains unresolved is validation evidence (all gates open),
certification, market labeling, repeatable cost, and support — so complete
kits are orderable **only** as risk-accepted experimental units for the
operator's own validation program, never as products, pilot units, or
field-deployed equipment with any compliance or performance claim.
