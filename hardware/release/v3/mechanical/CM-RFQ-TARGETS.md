# EcoCell v3 — CM RFQ targets and submission state

## Submission package (staged, ready)

`/tmp/rfq-pack/` contains everything every vendor needs (recreate if wiped —
all sources in this repo): ecocell-v3-fab.zip, BOM.csv, CPL.csv,
CM-RFQ-PACKAGE.md (cover scope), ENCLOSURE-LAND-DESIGN.md,
ENCLOSURE-WATER-DESIGN.md, KIT-BOM.csv, SEALING-PROCEDURE.md, cad/*.scad.

Refresh command:
```
mkdir -p /tmp/rfq-pack && cd hardware/release/v3 && cp electrical/ecocell-v3-fab.zip quote-pack/jlcpcb/BOM.csv quote-pack/jlcpcb/CPL.csv mechanical/CM-RFQ-PACKAGE.md mechanical/ENCLOSURE-LAND-DESIGN.md mechanical/ENCLOSURE-WATER-DESIGN.md mechanical/KIT-BOM.csv mechanical/SEALING-PROCEDURE.md mechanical/cad/*.scad /tmp/rfq-pack/
```

## Vendor targets (priority order)

| # | vendor | why | quote entry | status |
|---|--------|-----|-------------|--------|
| 1 | PCBWay OEM | only single vendor with full in-house scope: PCBA+CNC+box build+harnesses | pcbway.com/orderonline.aspx → Assembly=Yes → Box Build=Yes → upload docs | account creation started, not completed |
| 2 | MacroFab | US premium, dedicated account manager, box-build | macrofab.com platform RFQ | not started |
| 3 | Elecrow | confirmed box-build, cost tension vs PCBWay | elecrow.com quote | not started |
| 4 | Bittele (7pcb.com) | Toronto low-volume turnkey specialist | 7pcb.com quote | not started |
| 5 | Seeed Fusion | PCBA benchmark pricing, weak box-build | seeedstudio.com/fusion quote | not started |

## Auth approach

User's Gmail is logged in in the Brave debug browser (localhost:9222).
Prefer Google OAuth where offered; otherwise email+password registration and
click verification links via the Gmail tab. Google OAuth sometimes detects
browser automation — if blocked, fall back to manual registration + Gmail
verification-link clicking.

## Uniform submission parameters

- board: 2-layer, 80×110 mm, qty per tier (quote 10/10 pilot as primary)
- assembly: turnkey, box-build = yes
- upload: full /tmp/rfq-pack set; CM-RFQ-PACKAGE.md is the cover scope
- must-answer question in every submission: hydrostatic pressure-test
  capability (4.5 bar / 60 min per unit) in-house or subcontracted
- capture per vendor: pilot unit price land/water, NRE, lead time,
  pressure-test answer, deviations flagged → comparison table here

## Comparison tracking (fill as quotes arrive)

| vendor | land unit | water unit | NRE | lead | pressure test | notes |
|---|---|---|---|---|---|---|
| PCBWay | | | | | | |
| MacroFab | | | | | | |
| Elecrow | | | | | | |
| Bittele | | | | | | |
| Seeed | | | | | | |
