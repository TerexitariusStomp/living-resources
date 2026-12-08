# JLCPCB Standard PCBA order — preserved state (2026-… session)

> **Historical snapshot only — do not checkout or reproduce this order.**
> It predates the current v3.2 engineering candidate and references a
> WROOM-1 / RAK3172-TE design that does not match `BOM-CONTROLLED.csv`.
> The hardened PCB is still routing; wait for final DRC and regenerate the
> upload package from the current board before placing any order.

Snapshot of the Standard-tier turnkey order saved to cart under account
`terexmaps` (terexmaps@gmail.com), so it can be reproduced or switched back
if the Economic-tier experiment goes badly.

## Cart contents at time of snapshot

| Line | Qty | Price | Notes |
|---|---|---|---|
| PCB prototype `gerbers-ecocell-v3_Y2` (Y2-14318117A) | **5** | $8.80 | Green 1.6mm OSP, 2-day |
| Standard PCBA `SMT026120461250-14318117A` | **3** | $176.49 | Top side, 3–4 day |

Cart total shown: **$185.29** + shipping (~$25 UPS DDP est.).

**Known defect at snapshot:** PCB qty 5 vs PCBA qty 3 — turnkey requires
matched quantities. Fix at checkout: edit PCB line to qty 3 (or bump PCBA to 5).

## Standard PCBA price breakdown (qty 3)

- Components (26 BOM lines): $94.20
- Feeder loading: $40.30
- Setup: $25.75
- Stencil: $8.27
- X-ray: $4.95
- Engineering fee: $4.00
- Packaging/handling remainder: ~$0.51

## Part selections that must be reproduced on any re-run

BOM.csv already carries verified LCSC numbers — a fresh SMT order should
auto-match most lines. Manual fixes applied in the order session:

| Designator | Required | JLCPCB auto-pick was | Fix applied |
|---|---|---|---|
| R1,R2 (5.1k) | C105580 Yageo RC0603FR-071KL | 0-stock auto-match | Edit Part → C105580 |
| R3 (10k) | C98220 | 0-stock auto-match | Edit Part → C98220 |
| R4 (2k) | C105576 | 0-stock auto-match | Edit Part → C105576 |
| R5,R6 (4.7k) | C99782 | 0-stock auto-match | Edit Part → C99782 |
| L1 | C167212 FXL0630-R47-M (0.47µH) | wrong value 3.3µH | Edit Part → C167212 |
| D1 | C83329 SMAJ5.0A | unmatched | Edit Part → C83329 |
| MK1 (T5837) | C6909259 | 0 stock | confirmed via pre-order qty 3 |
| U16 (AHT20) | C2757850 | 0 stock | confirmed via pre-order qty 3 |
| U17 (HP203B) | C138665 | 0 stock | confirmed via pre-order qty 3 |
| U12 (XB8089AF) | C2760019 | 0 stock, SOP-8-EP vs our SOT-23-6 footprint | confirmed qty 3 — **DFM flag likely** |
| U9 | RAK3172-TE-9-SM-I (C?) | auto-matched **RAK3172-T-9-SM-I** (±2.5ppm vs ±0.5ppm) | left as -T-9 pending sign-off, or consign TE-9 |

## Reproduction recipe (Standard tier)

1. cart.jlcpcb.com/quote → upload `gerbers-ecocell-v3.zip`, spec:
   110×80mm, 2-layer, 1.6mm, 1oz, HASL→OSP, qty 3.
2. Enable PCB Assembly → **Standard** → top side → PCBA qty 3.
3. Upload `BOM.csv` + `CPL.csv` (mm units) → Process.
4. On "Do not place" dialog for unmatched connector refs → choose do-not-place.
5. Redo the Edit-Part fixes in the table above (search icon on each row,
   Select button on the result row — not the leaf span).
6. Accept auto-align prompt → Product Description:
   `Sensor\Controller\Precision Instrument` + free-text remark → Save to Cart.

## Economic-tier experiment log

- Goal: quantify Economic PCBA savings (published rates suggest setup
  $25.75→$8.18, stencil $8.27→$1.53, feeders $3.07/true-Extended vs
  $1.53/all; JLC guarantees Standard ≥ Economic + $14.93).
- Method: delete PCBA cart line → re-run SMT flow selecting Economic.
- Result: **Economic is not viable for this BOM without a redesign.**

### Economic eligibility findings (verified via JLCPCB API `componentProductType`)

`componentProductType`: 0=Economic+Standard, 1=Economic Only, 2=**Standard Only**.

| Part | LCSC | Type | Notes |
|---|---|---|---|
| U_S3 ESP32-S3-WROOM-1-N8R2 | C2913204 | **STD-ONLY** | ALL stocked ESP32-S3 modules are Standard-only |
| U_S3 alt N8/N8R8/N16* | C2913198/201/199/202/205 | **STD-ONLY** | every WROOM/MINI variant |
| U16 AHT20 | C2757850 | **STD-ONLY** | DFN temp+humidity |
| U9 RAK3172-T-9-SM-I | C19723909 | **STD-ONLY** | US915+TCXO+IPEX, 160 stock |
| U9 RAK3172-9-SM-I | C19723905 | **STD-ONLY** | US915+IPEX, 0 stock |
| Other 23 BOM lines | — | Econ+Std | passives, STM32, GNSS, RTC, etc. all qualify |

### Redesign paths that WOULD qualify (researched, not implemented)

1. **ESP32-S3FH4R2 (C3013940, $3.30, 4486 stock, Econ+Std)** or **ESP32-S3R8
   (C2913194, $3.08, 16916 stock, Econ+Std)** — bare QFN-56 chips, same S3
   silicon (FH4R2 keeps BT5.0+USB). Needs RF-section respin: chip antenna or
   U.FL matching, 40MHz crystal, ~15-20 passives. Firmware essentially
   unchanged (same chip; we don't use PSRAM, CONFIG_SPIRAM=n). Requires
   4MB-flash sdkconfig/partition tweak for FH4R2.
2. **U16**: AHT20 → **SHT40-AD1B-R2 (C2909890, $1.66)** or **HTU21D
   (C83479, $1.40)** — both Econ+Std, stocked, I2C temp+humidity. Driver
   change in `env_i2c.c` + BOM. ~+$1/unit.
3. **U9**: RAK3172-T-9-SM-NI (C19723907, Econ+Std, 46 stock, $8.29) —
   US915+TCXO but **no IPEX** → chip-antenna or direct-wire antenna mod
   instead of J9 connector. Same RUI3 firmware.

### Why it's probably not worth it

- Economic feeders: $3.07 × ~22 unique Extended parts ≈ $67.5/order vs
  Standard $1.53 × 26 ≈ $40 — the Extended-heavy BOM erases most savings.
- Net estimated delta at qty 5: only ~$5–10/unit cheaper, against a board
  respin (RF layout risk), firmware verification, and re-quote effort.
- Hybrid (Economic PCBA + hand-fit the 3 flagged parts) computes to a
  WASH or slightly worse — feeder penalty exceeds setup/stencil savings.
- Revisit only at production volume (qty 25+) if per-unit cost dominates.

---

## v3-E ECONOMIC RESPIN (implemented)

User approved the redesign. All three blockers replaced with
Economic-qualified parts:

| Ref | Was (Standard-only) | Now (Econ+Std) | LCSC |
|---|---|---|---|
| U_S3 | ESP32-S3-WROOM-1-N8R2 | ESP32-S3FH4R2 QFN-56 | C3013940 |
| U16 | AHT20 | SHT40-AD1B-R2 | C2909890 |
| U9 | RAK3172-TE-9-SM-I | RAK3172-T-9-SM-NI | C19723907 |

New S3 support circuitry added: Y1 40MHz crystal (C47089419), L1 24nH
XTAL series, C32/C33 18pF load caps, C25-C30 rail decoupling, C31 bulk,
C34 1uF + R7 10k CHIP_PU RC, R8 GPIO0 pull-up, R9/R10 GPIO45/46 strap
pull-downs, R11 0R LNA_IN feed, J10 2.4GHz antenna (hand-fit).

Firmware: sdkconfig flash 8MB→4MB (FH4R2 embedded flash); GPIO map
unchanged (same logical GPIO numbers); env_i2c.c aht20_read→sht40_read
(0x44, 0xFD measurement command).

Compliance note: bare FH4R2 loses module certification — v3-E boards are
engineering/pilot only (RADIO-INTEGRATION.md). WROOM BOM remains the
sale baseline in BOM-DRAFT/V3.md.
