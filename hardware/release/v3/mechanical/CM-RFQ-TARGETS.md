# EcoCell v3 — CM RFQ targets and submission state

**Status: HOLD. Do not submit RFQs, create vendor orders, upload design files,
or use account automation from this package.** The current v3 board and
enclosure package is an unvalidated engineering candidate. This file only
tracks candidate vendor research for use after the release gates permit a
first-article procurement action.

## Submission package (staging recipe only — not approved for release)

`/tmp/rfq-pack/` may be recreated locally for internal comparison once the
hold is lifted; all sources are in this repository. It must be regenerated
from the exact reviewed board revision and must include a revision-specific
hash manifest before any external use.

Refresh command, only after authorization:

```
mkdir -p /tmp/rfq-pack && cd hardware/release/v3 && cp electrical/ecocell-v3-fab.zip quote-pack/jlcpcb/BOM.csv quote-pack/jlcpcb/CPL.csv mechanical/CM-RFQ-PACKAGE.md mechanical/ENCLOSURE-LAND-DESIGN.md mechanical/ENCLOSURE-WATER-DESIGN.md mechanical/KIT-BOM.csv mechanical/SEALING-PROCEDURE.md mechanical/cad/*.scad /tmp/rfq-pack/
```

When authorization is granted, the review package must also include
`ENGINEERING-ORDER-PACKAGE.md`, `mechanical/PENETRATION-LAYOUT-LAND.csv`,
`mechanical/order-files/` and the ECO/release reports. The wet-cap STL with
P1/P2 cable bores is not an approved manufacturing input.

## Vendor targets (priority order)

| # | vendor | why | quote entry | status |
|---|--------|-----|-------------|--------|
| 1 | PCBWay OEM | potential single-vendor scope: PCBA+CNC+box build+harnesses | pcbway.com/orderonline.aspx | research only; not contacted |
| 2 | MacroFab | US premium, dedicated account manager, box-build | macrofab.com platform RFQ | research only; not contacted |
| 3 | Elecrow | confirmed box-build, cost tension vs PCBWay | elecrow.com quote | research only; not contacted |
| 4 | Bittele (7pcb.com) | Toronto low-volume turnkey specialist | 7pcb.com quote | research only; not contacted |
| 5 | Seeed Fusion | PCBA benchmark pricing, weak box-build | seeedstudio.com/fusion quote | research only; not contacted |

## Submission rules when eventually authorized

- use normal authenticated vendor portals manually; do not automate accounts,
  credential entry, email verification, or checkout from this repository
- board: final reviewed revision only, with quantity per approved tier
- assembly: turnkey, box-build = yes
- upload: freshly generated authorized package, never a saved cart or stale ZIP
- must-answer question in every submission: hydrostatic pressure-test
  capability (4.5 bar / 60 min per unit) in-house or subcontracted
- capture per vendor: pilot unit price land/water, NRE, lead time,
  pressure-test answer, deviations flagged, quality-system evidence, and
  written acceptance of the current design package

## Comparison tracking (fill only from written quotes)

| vendor | land unit | water unit | NRE | lead | pressure test | notes |
|---|---|---|---|---|---|---|
| PCBWay | | | | | | |
| MacroFab | | | | | | |
| Elecrow | | | | | | |
| Bittele | | | | | | |
| Seeed | | | | | | |
