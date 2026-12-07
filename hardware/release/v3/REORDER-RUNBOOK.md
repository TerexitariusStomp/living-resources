# EcoCell v3.2 — FINAL ROUTED ORDER PACKAGE (2026-12-06)

## Current truth — use this section, not older notes below

**The board is routed, installed, and exported.** Use only these fresh files:

- Gerbers/drill zip: `hardware/release/v3/electrical/ecocell-v3-fab.zip`
  (sha256 `728604bd2b4e0f2f889457e97bdec9ee6258987a024b5aeb1f8cbd9ab37aa1f1`)
- JLC BOM: `hardware/release/v3/quote-pack/jlcpcb/BOM.csv` — 34 grouped lines,
  every line has an LCSC part number
- JLC CPL: `hardware/release/v3/quote-pack/jlcpcb/CPL.csv` — 82 SMT placements,
  exactly matched by the BOM (0 missing / 0 extra)

Final KiCad DRC: **0 unconnected pads; no electrical or mechanical errors**.
Remaining DRC output is 87 cosmetic silkscreen warnings only (57
silk-over-copper, 30 silk-overlap). These are accepted for first articles;
fabs normally clip silk at solder mask. The old scaffold text “NOT ROUTED”
was removed, edge-clipped silk was fixed, dangling copper/vias were cleaned,
and close duplicate vias were merged.

Late hardware corrections in the final board:

- U_ENV GND is connected through a legal right-side escape and a fab-legal
  0.45mm/0.3mm via outside the sensor keepout.
- T5837 acoustic hole is now a **0.5mm NPTH**, matching the datasheet's
  recommended 0.5–1.0mm sound hole; it is not a zero-annulus plated pad.
- C34 is 1µF (CHIP_PU delay), L1 is deleted, L_PWR is the datasheet-nominal
  1µH inductor C404500, and the TPS63802 feedback divider is 560k/100k.

**Do not check out the stale $242.89 v3.0 JLCPCB cart.** Upload the fresh zip,
BOM, and CPL as a new quote/order. Historical quotes below are cost context
only. Routing postmortem details are in `electrical/ROUTING-LESSONS.md`.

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
   - 1uH power inductor 6.3x6.3mm >=3A sat (L_PWR — was FXL0630-R47-M,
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
  (TP_U5 pogo array exists — provide as the programming interface,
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
