# v3 mechanical release package

## Contents

- `ENCLOSURE-REQUIREMENTS.md` — environmental/RF/service requirements (source)
- `ENCLOSURE-LAND-DESIGN.md` — engineering-candidate land enclosure design,
  penetration schedule, acoustic path, BOM and validation protocol
- `PENETRATION-LAYOUT-LAND.csv` — candidate first-article hole coordinates;
  not approved for machining until physical enclosure/gasket review
- `../ENGINEERING-ORDER-PACKAGE.md` — exact first-article sequencing, quote
  scope, frozen PCB hashes and explicit exclusions
- `ENCLOSURE-WATER-DESIGN.md` — 30 m target pressure housing design with
  structural calculations, corrected O-ring sizing and proof-test protocol;
  water ingress performance is not yet qualified
- `cad/enclosure_land_plate.scad` — parametric adapter plate with H1-H4 board
  holes and Hammond insert pattern
- `cad/enclosure_water_endcap.scad` — parametric dry/wet end-cap candidate
  with corrected radial gland depth and a through pressure-test port
- `cad/enclosure_water_sled.scad` — parametric internal sled matching H1-H4
- `order-files/` — generated STL quote/fit-check meshes and SHA-256 manifest
- `INSTALL-INTERFACE.md` / `SEALING-PROCEDURE.md` — install + close/service
- `KIT-BOM.csv` — per-variant BOM with procurement status and explicit
  blocked items; engineering quote candidates are not validated product SKUs
- `ecocell-v3-board.step` — board solid model for fit-checks

## Verification state (honest)

- no enclosure has been built, immersed, pressure-tested, or fitted with a
  first-article board
- the board H1-H4 holes now match the land plate and water sled CAD; the PCBA
  pattern is trapezoidal, not the previous corner-rectangle assumption
- CAD parts compile and STL meshes are reproducible; Hammond molded-insert
  coordinates, pipe bore/cap fit and all penetrations still need physical
  first-article verification
- land P5 camera-window geometry, water P1/P2 cable selection, permanent
  pressure-test service plug and C4D head remain open; the corresponding
  completed enclosure variants are not order-ready
- per-unit acceptance is by test, not by design review: land = immersion
  screening per ENCLOSURE-LAND-DESIGN §8; water = hydrostatic proof per
  ENCLOSURE-WATER-DESIGN §7

## Still required before sale

- first-article fit-check of PCBA in both enclosures
- ingress/pressure test evidence on file
- UV/material aging review for land enclosure at deployment market
