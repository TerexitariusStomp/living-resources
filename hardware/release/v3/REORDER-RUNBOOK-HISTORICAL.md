# EcoCell v3.2 — pre-order validation runbook

## Current truth — use this section, not older notes below

**HARD HOLD for production, sale, and field deployment.** The routed v3.2
engineering candidate is installed; physical DRC and ERC are clean, and the
Gerber/BOM/CPL outputs are synchronized. Full schematic/PCB parity is now
clean (0 warnings) with native KiCad no-connect net naming, regression-gated
by `tools/pcb/audit_v3_parity.py`. There is still no first-article,
independent-review, RF/EMC, regulatory, or mechanical-fit evidence. Do not
treat the package as production-approved.

The repository package check passes. The controlled BOM has 49 grouped
lines; the JLCPCB CPL has 115 placements. Current DRC/parity reports, hashes,
and validation status are recorded in `PRODUCTION-HARDENING-STATE.md`.
`electrical/PARITY-DISPOSITIONS.csv` is the regression-audit output; it is
empty while parity is clean and is not a substitute for datasheet or
independent review.

## Substitution outcome (2026-12-07) — read before ordering

The board now carries substitute parts because the originals were
unassemblable at JLCPCB: J1 is TYPE-C-31-M-12 (C165948) and MK1 is
SPH0641LU4H-1 (C2879853). The controlled BOM and JLC BOM already carry
these numbers — do not "correct" them back to USB4105/T5837.

When running the JLCPCB SMT flow:

- After Process BOM & CPL, MK1 (SPH0641LU4H-1) and U17 (HP203B) arrive
  UNCHECKED — JLC flags both "assembly difficult, reviewed after order".
  Manually check both rows or the order silently drops them (qty 0).
  This is a notice, not a stockout; both assemble as standard PCBA with
  post-order review.
- Rotation state verified 2026-12-07 in the placement viewer: MK1 pin-1
  upper-left matches footprint pad 1 (rotation 0 correct); J1 pin row
  faces the board interior. U9 RAK3172 has no JLC 3D model — rely on
  JLC's pre-production placement confirmation for it, every order.
- Gerber detection should read "2 layer board of 80x110mm"; expect JLC
  to add edge rails (panel becomes 110x90mm).

## U9 RAK3172 rotation reference card (for JLC pre-production review)

JLC has no 3D model for the RAK3172, so the preview cannot show its
orientation. When JLC sends the pre-production placement confirmation,
verify U9 with these geometric facts (board coordinates, mm):

- U9 center (94, 12), CPL rotation 180.
- The module's 12-pin edge (pins 1-12) must face EAST toward the board
  edge / antenna connector; the 8-pin edge (17-24) faces the board
  interior. Edge pin counts are visually distinguishable: 12 vs 8 vs 8
  vs 4.
- Pin 12 (LORA_RF output) must land at approximately (101.4, 6.75),
  within ~5 mm of the J9 antenna U.FL connector at (106, 5). If the RF
  pad is anywhere else, the module is rotated wrong — reject the
  placement confirmation.
- Pin 1 (UART2_RXD) lands at approx (101.4, 17.75); pin 24 (VDD) at
  approx (86.6, 17.75).

## Debug/probe access (verified present 2026-12-07)

The design already carries routed probe pads — no soldering needed for
first-article debug:

- TP1 at (55, 30) top side: SYS_3V3, GND, SWDIO, SWCLK, U5_NRST,
  U5_UART_TX — small pads (0.9x0.8 mm at 1.3 mm pitch): use fine probes;
  a full-size pogo array is a documented v3.3 improvement.
- TP2 at (76, 47): VIN_5V, GND, VBAT_RAW, VIN_SENSE, VSYS_OR, SYS_3V3.
- TP3 at (46, 26): SYS_3V3, GND, S3_EN, S3_BOOT, S3_UART_TX, S3_UART_RX.
- TP4 at (61.5, 28.8): U5_UART_RX (large 1.5 mm pad).

Before a production or commercial order, require all of the following from
the same final board revision:

- full schematic/PCB parity remains clean (regression-gated; any new warning fails the audit)
- `tools/pcb/audit_v3_layout.py` advisory findings are reviewed (RF feeds, decoupling distances, stitching)
- `tools/pcb/export_v3_fab.py` completes successfully
- controlled BOM, JLC BOM, required placements, and JLC CPL coverage checks pass
- fab zip and all generated outputs are reviewed and their hashes recorded
- independent schematic/layout review and first-article evidence are complete
- RF/EMC, regulatory, and mechanical gates are complete for each destination market

**Do not check out either historical JLCPCB cart** described below. They do
not match the current v3.2 candidate. Earlier routing and DRC claims in this
file are historical notes, not evidence for the current candidate.

---

# EcoCell v3.1 — reorder runbook (next session)

## State
- v3.1 redesign committed: all datasheet-verified fatal-defect fixes
  (see electrical/DESIGN-v3.1-CHANGES.md). DO NOT check out the old
  cart order `ecocell-v3-fab_Y3` — its gerbers are the broken v3.0 design.
- Routing pipeline regenerates gerbers/CPL automatically.
- BOM-DRAFT.csv updated for v3.1 (new passives, LM66100 x4, no L1).

## Remaining before order upload
1. LCSC part numbers needed for new/changed jellybean parts (look up
   in the JLC assembly BOM editor at upload time — all commodity):
   - 369k 0603 1% (R12), 82k 0603 1% (R13), 1k 0603 1% (R16)
   - 100k 0603 1% x6 (R15,R17-R19,R23,R24)
   - 20mR 0805 1% 0.5W current shunt (R14)
   - 10k 0603 1%: reuse C25804 (add R20,R21,R22 designators)
   - LM66100DCKR: reuse C2869734, qty now 4
   - 1uH power inductor 6.3x6.3mm >=3A sat (L1 — was FXL0630-R47-M,
     need 1R0 sibling or equivalent)
   - crystal 40MHz: C47089419 stays; 18pF load caps stay
2. XB8089AF: verify JLC part C2760019 package is SOP-8-EP (matches the
   corrected SOP-8-PP footprint — consistent at last check).
3. INA180A4: order the exact orderable with pinout A in SOT-23-5
   (INA180A4IDBVR — verify pinout variant on the TI ordering page at
   upload; worst case current telemetry misreads, no damage).

## Order configuration decisions (user requirements)
- Programming service is Standard-PCBA-only (~$8 fee + ~$8/hr).
  RECOMMENDED PATH: evaluate cost delta Standard vs Economic at upload;
  if large, alternative is first-boot self-provisioning:
  ESP32-S3 can be factory-flashed even on Economic?? — NO, confirmed
  Standard-only. Decide with user: pay Standard or bench-flash once.
- Firmware images needed at order time: merged ESP32-S3 factory bin
  (bootloader+partition+app) + STM32U5 hex. BOTH chips — JLC will
  evaluate whether they can program both; the U5 needs SWD access
  (TP1 pogo array exists — provide as the programming interface,
  or they use the USB-C for the S3).
- Hand-fit elimination: connectors are still mechanical placeholders.
  True zero-hand-work needs real connector footprints + parts (USB-C,
  FPC-24, JST) — NOT done in v3.1; scope for a v3.2 mechanical pass.
  Batteries/antennas/camera-FPC latch are inherently hand-integrated.

## Upload flow (proven automation notes)
- easyeda.com/order quote page; inject file inputs via CDP in Brave
  debug session (port 9222, profile persists login as terexmaps)
- surface finish MUST be LeadFree HASL for Economic (OSP blocks it)
- the 3 difficult parts (T5837/HP203B/XB8089AF) need API-driven
  (HISTORICAL — pre-substitution note; MK1 is now SPH0641LU4H-1)
  selection: bomCpl/row/update/selectStatus with selectStatus:1 —
  checkboxes are cosmetic (see git history cdd3b20 notes)
- product description cascader: Sensor/Controller/Precision Instrument
  / Temperature Sensor - HS 902590

## DONE (v3.2 commit): exotic-part footprint work package — all 5 real footprints integrated

All five parts now use exact EasyEDA/LCSC footprints
(in hardware/release/v3/lib.pretty/) with datasheet-verified pin
mappings. ATGM332D bonus: active antenna power is internal to
the module — active or passive antennas both work.

## Pinout corrections already applied in generators (committed)
- T5837: 7-pin verified — 1=DATA 2=SELECT(tie GND) 3=GND 4/5=NC-GND
  6=CLK 7=VDD — applied in gen_v3_pcb/gen_v3_sch
- HP203B: QFN-8 verified — 2=GND 3=VDD 5=SCL 6=SDA 8=CSB-high — applied
- BH1730FVC: 6-pin WSOF6 verified — 1=VCC 2=INT 3=GND 4=SDA 5=DVI(=VCC)
  6=SCL — applied
- STILL UNVERIFIED (must check before v3.2 regen): RX8900CE SON-10
  pinout/land, ATGM332D-6N-74 module pad geometry — both currently
  fantasy arrays.

## Pipeline state at session end
- freerouting running in background (nohup, survives session):
  pid in `ps aux | grep freerouting`, log at /tmp/pipeline_v31.log,
  stages: route -> heal loop -> clean -> zones -> drc -> fab export.
- NOTE: this run is a routability benchmark on pre-pinout-fix data.
  FINAL sequence after exotic land patterns land: regenerate PCB ->
  rerun /tmp/pipeline_v31.sh (regenerate it from git history if /tmp
  cleared) -> verify drc-report.txt zero electrical violations ->
  reorder per the upload flow above.

## T5837 verified footprint data (datasheet figures read directly)

Pin positions (TOP VIEW, terminal side down — MIRROR X for PCB bottom view!):
```
  5(NC)   ring     4(NC)
        (pin 3)
  6 CLK           2 SELECT
  7 VDD           1 DATA
```
- pin 3 GND = the annular ring pad itself (phi 1.025 inner / phi 1.625 outer)
- 4 large rectangular pads 0.522x0.725mm in 2x2 = pins 1,2,6,7
- 2 small pads 0.30x0.30mm at top = pins 4,5 (NC, tie GND)
- land figure dims: rows 1.675mm apart vertically; horizontal dims
  0.82/1.252/0.74 (column spacing interpretation needs care at draw time)
- REQUIRES PCB sound hole 0.5-1.0mm at center, NO paste on hole
- wiring: 1=PDM_DATA 2=GND(right ch) 3=GND 4/5=GND 6=PDM_CLK 7=SENSOR_3V3
- figures captured at /tmp/t5837_p8.png (pin config) /tmp/t5837_p17.png
  (land pattern) — re-extract from DS-000447 if /tmp cleared
