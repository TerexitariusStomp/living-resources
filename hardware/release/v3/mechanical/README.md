# v3 mechanical release package

## Contents

- `ENCLOSURE-REQUIREMENTS.md` — environmental/RF/service requirements (source)
- `ENCLOSURE-LAND-DESIGN.md` — buildable land enclosure design: verified
  Hammond 1554H2GY base, penetration schedule, acoustic path, BOM, assembly
- `ENCLOSURE-WATER-DESIGN.md` — buildable submersible design: 30m-rated
  hypersaline pressure housing, structural calcs, O-ring grooves, proof-test
  protocol, Salton Sea corrosion/fouling provisions
- `cad/enclosure_land_plate.scad` — parametric adapter plate (compiles to STL)
- `cad/enclosure_water_endcap.scad` — parametric end cap with O-ring grooves
- `cad/enclosure_water_sled.scad` — parametric internal sled
- `INSTALL-INTERFACE.md` / `SEALING-PROCEDURE.md` — install + close/service
- `KIT-BOM.csv` — kit BOM with concrete selections replacing former TBDs
- `ecocell-v3-board.step` — board solid model for fit-checks

## Verification state (honest)

- designs are frozen for first field units but NOT yet physically validated:
  no enclosure has been built, immersed, pressure-tested, or fitted with a
  first-article board
- CAD parts compile; verify board hole patterns and Hammond insert patterns
  against physical parts before cutting (flagged in file headers)
- per-unit acceptance is by test, not by design review: land = immersion
  screening per ENCLOSURE-LAND-DESIGN §8; water = hydrostatic proof per
  ENCLOSURE-WATER-DESIGN §7

## Still required before sale

- first-article fit-check of PCBA in both enclosures
- ingress/pressure test evidence on file
- UV/material aging review for land enclosure at deployment market
