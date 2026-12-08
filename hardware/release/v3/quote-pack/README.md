<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell v3 — quote pack

> **Production/sale hold.** The installed v3.2 engineering candidate passes
> physical DRC and ERC; its 49-line controlled BOM, 115-placement CPL, and
> Gerber/drill package were regenerated and pass repository package checks.
> Full schematic/PCB parity still has 156 warning-level net/pin differences,
> and no first-article, independent-review, RF/EMC, regulatory, or mechanical
> evidence exists. Do not use this pack for a production or commercial order.
> Historical carts and quote tables below are not current approvals; recheck
> stock, price, and variant details before any engineering-prototype order.

Historical vendor-quote context plus current source pointers. The current
engineering package is not production-approved; see
`../PRODUCTION-HARDENING-STATE.md` and `../REORDER-RUNBOOK.md`.

## v3-E Economic respin (historical quote basis)

The board was respun to qualify for JLCPCB **Economic PCBA** (the original
Standard quote was $185.29 for 3). Three Standard-only parts were replaced:

| Was | Now | LCSC | Why |
|---|---|---|---|
| ESP32-S3-WROOM-1-N8R2 module | ESP32-S3FH4R2 bare chip + 40MHz crystal + RF/clocksupport passives | C3013940 | module is Standard-only; chip is Econ+Std |
| AHT20 | SHT40-AD1B-R2 (same I2C temp/humidity function) | C2909890 | AHT20 Standard-only |
| RAK3172-T-9-SM-I (IPEX) | RAK3172-T-9-SM-NI (RF pad, wire antenna) | C19723907 | -I variant Standard-only |

The 2026-12-04 vendor check covered a previous 34-line BOM only. It does not
verify stock, eligibility, or pricing for the current 49-line BOM; re-run the
supplier matcher at quote time. The historical quote favored Basic parts
where possible.

Compliance note: the bare ESP32-S3FH4R2 loses the module's pre-certified
radio path — this respin is **engineering-prototype only**, not for sale
units, until EMC/intentional-radiator testing. See
`../compliance/RADIO-INTEGRATION.md`.

## What's here

```
jlcpcb/  gerbers-ecocell-v3.zip   (Gerbers + drill, 2-layer)
         BOM.csv                 JLCPCB format (Comment, Designator, Footprint, LCSC Part #)
         CPL.csv                 JLCPCB format (Designator, Mid X, Mid Y, Layer, Rotation)
pcbway/  gerbers-ecocell-v3.zip   same Gerber set
         BOM.csv                 PCBWay format (Qty, Designator, Footprint, MPN, Mfr, Remark)
         CPL.csv                 same CPL as JLCPCB
```

## Board specs to enter (identical on every site)

| Field | Value |
|---|---|
| Dimensions | 110 mm × 80 mm |
| Layers | 2 |
| Material | FR-4, TG150 (default is fine) |
| Thickness | 1.6 mm |
| Copper | 1 oz outer |
| Solder mask | green (any) |
| Silkscreen | white (any) |
| Surface finish | HASL lead-free (REQUIRED for Economic PCBA — OSP disables it) |
| Min hole | within fab defaults |
| Quantity | quote both **3** and **10** |
| Assembly | SMT, top side only — current JLC files contain 49 grouped BOM lines and 115 placements; verify machine eligibility in the live matcher |

## Per-site notes

### JLCPCB (jlcpcb.com → Instant Quote → upload gerbers zip)
1. PCB quote: upload `gerbers-ecocell-v3.zip`, enter table above.
2. Enable **PCB Assembly** → Economic → top side (v3-E respin: all parts Economic-qualified).
3. Upload `BOM.csv` then `CPL.csv`; their matcher will flag any LCSC
   numbers it can't source — most passives/MPNs in the BOM already carry
   LCSC `C…` numbers; the matcher may still need picks for module MPNs
   (RAK3172-TE-9-SM-I may not be in JLC stock — see "sourcing gaps").
4. Confirm component orientations in their 3D preview before submitting.

### PCBWay (pcbway.com → Instant Quote → PCB+Assembly)
Same upload flow; their BOM format is in `pcbway/BOM.csv`. Parts they
can't source go to consignment or manual-quote lines.

### NextPCB (nextpcb.com — check the $200 SMT promo)
Same files work. Standard turnkey at qty 3–10; the "$200 off eligible
SMT" discount applies at checkout if parts qualify. Report promo cash
price and repeatable price separately.

### Elecrow — manual quote only; email the jlcpcb/ files.

## Sourcing gaps (expect these on every quote)

- **RAK3172-TE-9-SM-I** (SKU 306054, ±0.5 ppm TCXO): not stocked by
  JLCPCB. The live turnkey order uses **RAK3172-T-9-SM-I**
  (C19723909, ±2.5 ppm) because JLC does not carry the TE variant. Treat
  T-9 as a documented variant deviation, not a like-for-like substitute.
- **ATGM332D-6N-74** and a few LCSC `C…` MPNs may need matcher picks.
- **Connectors, antenna, camera FPC, battery pack, harnesses** are
  excluded from both BOMs by design — hand-fit at bring-up.
- **Passives are now placed and billed** with verified LCSC numbers:
  100 nF/2.2 µF/10 µF/22 µF caps, 5.1 k/10 k/2 k/4.7 k 1% resistors,
  fuse, TVS and inductor. Turnkey assembly covers all 48 SMT placements.
- `L1` is **C167212 FXL0630-R47-M** (0.47 µH, 18 A, 7×6.6 mm) on a
  6.3×6.3 mm footprint — verify pad fit or swap to a 6×6 mm 0.47 µH part
  before fabrication. The quote includes it.
- The live JLCPCB order has **all 26 BOM lines at qty 3**. MK1 (T5837),
  U16 (AHT20), U17 (HP203B) and U12 (XB8089AF) were re-selected
  and priced; U12 had exactly 3 in stock and U16 was pre-order/consign,
  so confirm lead time at checkout.
- Historical v3-E quote files used 60/48-placement CPL variants. They are not
  the current source; use the regenerated current JLC files only after
  rechecking BOM/CPL coverage and live machine-assembly eligibility.

## Real quotes captured (Dec 2026, gerbers actually uploaded)

| Vendor | Scope | Quoted | Notes |
|---|---|---|---|
| JLCPCB | PCB only, qty 3 / qty 10 | **$8.30** both | 2-layer 110×80 auto-parsed; shipping $25.51 UPS DDP |
| **JLCPCB** | **turnkey PCBA, qty 3 — ALL 26 lines assembled** | **$185.29 total (~$61.8/board) + ship** | **saved to cart** (account `terexmaps`); PCB $8.80 + PCBA $176.49 (setup $25.75, stencil $8.27, components 26 items $94.20, feeders $40.30, SMT $2.51, X-ray $4.95, pkg $0.51); build PCB 2d + asm 3–4d, expedite 2–3d +$49.63; weight 762.3 g |
| PCBWay | PCB only, qty 3 | price at checkout | DHL $28.95 offset by −$28.95 first-order promo; stencil $15 |
| NextPCB | PCB only, qty 5 | **$9.95** 1st order ($29.95 reg) | shipping $15.45–25.45 |
| **NextPCB** | **turnkey PCBA, qty 5** | **$258.33 total (~$52/unit)** | PCB $65.62 + BOM $121.53 + SMT/assembly/materials/setup/fees − **$200 promo**; 11–16 days |

NextPCB turnkey breakdown: SMT $71.18, setup $50, material $20,
assembly $138.74, operation fee $62.44; subtotal $458.33 − $200 promo.
Excludes manual-quote parts — RAK3172-TE-9 likely consigned regardless.

### JLCPCB match caveats — RESOLVED in-order (Dec 2026)

All 26 BOM lines now carry qty 3 and are assembled by JLCPCB. Fixes
applied live via Edit-Part on the SMT order:

- **Resistors** → Yageo RC0603FR in-stock parts: R1/R2 C105580,
  R3 C98220, R4 C105576, R5/R6 C99782.
- **L1** → FXL0630-R47-M C167212 (0.47 µH, 18 A) — corrects both the
  wrong auto-match (3.3 µH) and the old 1 µH spec error.
- **D1** → SMAJ5.0A C83329; **MK1** T5837 C6909259; **U16** AHT20
  C2757850; **U17** HP203B C138665; **U12** XB8089AF C2760019 —
  all confirmed qty 3 (JLCPCB pre-order/consign covers zero-stock lines).
- **U9 = RAK3172-T-9-SM-I (C19723909)** — ⚠️ **variant deviation**:
  JLCPCB does not stock RAK3172-**TE**-9-SM-I. -T-9 has ±2.5 ppm TCXO
  vs -TE-9's ±0.5 ppm; same 900 MHz band, IPEX, -40..85 °C. Pin- and
  firmware-compatible, but the market-matrix cert reference names the
  TE part — needs engineering/regulatory sign-off or consign TE-9
  (RAK store SKU 306054) and hand-fit.
- **XB8089AF package check**: JLC lists it as SOP-8-EP but our
  footprint is SOT-23-6 — verify package before ordering (JLC DFM
  review will flag if wrong).
- **Cart state**: PCB line qty 5 vs PCBA line qty 3 — set PCB qty to 3
  (Custom Qty) or bump assembly to 5 at checkout; JLCPCB requires
  matched quantities for turnkey.
- Connectors/test pads excluded by design (hand-fit).

## Honesty check

These quotes are for **engineering first articles**, not production.
BOM-DRAFT still has candidate rows; the board lacks peer review and
impedance rules; sale remains blocked in `manifest.json`.
The ~$52/unit NextPCB figure is a **promotional first-order price**,
not sustainable production cost — repeat orders reprice without the
$200 discount and manual-quote parts add on top.

## JLCPCB Economic PCBA quote — HISTORICAL, DO NOT CHECK OUT

**Historical cart snapshot: total $242.89 for qty 5 turnkey. STALE — do not check out; regenerate the order from the current files.**
Cart entries (account terexmaps):

```
ecocell-v3-fab_Y3  PCB prototype      qty 5   $9.60   (green, 1.6mm, LeadFree HASL, 24h)
ecocell-v3-fab_Y3  Economic PCBA      qty 5  $233.29  (top side, 1-2 days)
                   ---------
                   total             $242.89
```

PCBA breakdown: setup $8.24, stencil $1.55, components (30 items)
$153.76, extended-components fee $64.89, SMT assembly $3.94,
nitrogen reflow $0.91. pcbFileNo 657597c403af4edea220fc0b169d81b5.
Shipping extra (~$25.51 UPS DDP). Product description filed as
"Temperature Sensor — HS Code 902590".

Key facts learned placing it:

- **All three "difficult processing" parts (MK1 T5837, U17 HP203B,
  U12 XB8089AF) ARE included in the assembly** — stock was fine
  (the zero readings were cached analysis artifacts). Per JLCPCB
  policy these lines are reviewed after the order is placed; if
  advanced PCBA options are required, additional fees are charged and
  the review result arrives by email. Budget a small contingency.
- **Economic PCBA accepted the 0.1mm/0.12mm design-rule gerbers with
  no surcharge** — the Economic blocker was never trace width, it was
  OSP surface finish. LeadFree HASL is required and selected.
- Economic qty capped at 5 for this board; edge rails auto-added by
  JLCPCB (panel becomes 110x90mm).
- The order UI's part-selection checkboxes are zero-size hidden inputs;
  automation had to drive the selection API
  (`bomCpl/row/update/selectStatus`, selectStatus:1) directly — noted
  in case of re-orders.

## Fab-readiness status (2026-12-04, post-routing)

**The board is now FULLY DRC-clean and fab-ready: 0 violations, 0 unconnected.**

- **0 DRC violations of any kind; 0 unconnected items**
- cosmetic pass completed: all silkscreen references repositioned clear
  of copper/edges/each other; annotation texts moved to Cmts.User;
  dangling stubs and dead escape tails trimmed
- Design rules: 0.1mm clearance / 0.12mm width — at JLCPCB's minimum
  capability. **Verify at order time that Economic PCBA accepts these;
  if quoting shows a surcharge or rejection, the fallback is Standard
  PCBA (same gerbers, no re-quote of parts needed) or relaxing the
  rules + one more autoroute pass.**
- CPL regenerated: 65 placements (all BOM-covered parts, connectors
  and testpoints excluded)
- Routing architecture notes: 6 parallel vertical escape trunks carry
  QFN bottom-row pins 21-26 (0.4mm pitch) to y26.3 on F.Cu; signal
  egress rides B-layer vertical highways x15.4-19.8 to the camera
  connector; power rails were kept out of the escape window x14-20/
  y19-26. U16 footprint rule area relaxed to allow pad-connection
  tracks/vias (thermal mass impact negligible at these trace sizes).
