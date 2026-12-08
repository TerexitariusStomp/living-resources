## Substitution surgery COMPLETE (2026-12-07)

J1 (USB-C) and MK1 (mic) were unassemblable at JLCPCB (24-day lead / zero
assembly stock) and have been substituted directly on the release board:
J1 -> TYPE-C-31-M-12 (C165948), MK1 -> SPH0641LU4H-1 (C2879853, same
bottom-port PDM class, acoustic hole retained). Surgery performed with
tools/pcb/substitute_v3_parts.py plus FreeRouting re-route of the two
surgery zones and manual completion passes; full facts and procedure in
SUBSTITUTION-SURGERY.md. Schematic regenerated and BOMs updated to the
new LCSC numbers.

Post-surgery validation state:

- Error-level physical DRC: 0 violations, 0 unconnected pads. Schematic
  parity: 0 differences. ERC: 0 errors, 0 warnings.
- Seven warning-level items remain and are the documented accepted set:
  2 silk_edge_clearance on the J1 edge connector (inherent to edge-mount
  silk) and 5 track_dangling stubs on low-speed nets (SENSOR_3V3, CC2_RD
  x2, PDM_CLK, PDM_DATA) — first-article bring-up review items.
  tools/pcb/audit_v3_parity.py encodes this exact set: any error, any
  unconnected pad, any parity difference, or any NEW warning fails the
  gate; drift in the accepted set also fails.
- Fab package regenerated: ecocell-v3-fab.zip SHA256
  `eb63d77c10b3375df5f773f81c368e16ee49da01acd0aba60befe05fd772a1ec`,
  17 Gerber/drill files. BOM 49 lines, CPL 115 placements.
  pygerber renders of the surgery zones show correct fanout at both
  substituted footprints (J1 16-pad row with mounting tabs, MK1 acoustic
  hole with PDM pair fanout).

JLCPCB re-verification (draft `ecocell-v3-fab`, pcbFileNo
19d29cad3a784718a1e7400f3e5f4aeb, 2026-12-07):

- Gerbers accepted: "Detected 2 layer board of 80x110mm".
- BOM 49/49 lines matched. C165948 and C2879853 both selectable with
  live assembly stock. NOTE: MK1 and U17 (HP203B) arrive UNCHECKED by
  default because JLC flags them "assembly difficulty: high / reviewed
  after order" — they must be manually checked in the BOM review or the
  order silently drops them (qty 0). Both were checked and priced.
- Rotation preview verified in the placement viewer: MK1 pin-1 marker
  sits upper-left, matching footprint pad 1 at (-0.8375,-1.304) — correct
  at CPL rotation 0. J1 pin row faces the board interior — correct.
  Positions of all parts consistent with the design. Residual risk:
  U9 RAK3172 still renders as a placeholder block (no JLC 3D model);
  its orientation relies on JLC's pre-production placement review, as
  documented before.
- Nothing ordered; the draft auto-saved in the account.

## Critical-circuit design audit (2026-12-07, pre-order)

A systematic audit of first-article killer circuits against manufacturer
pin data. All machine-checkable items pass:

- U5 power (verified against ST open-pin-data for STM32U575ZGTx):
  VCAP pin 70 has C9 2.2 uF to GND only (not externally powered);
  VREF+ (pin 32) and VDDA (33) correctly at SYS_3V3; VDDUSB (106),
  VBAT (6), VDDIO2 (95/131) all correctly terminated.
- Debug access: TP1/TP2/TP3 probe arrays exist on the board and are
  fully routed (DRC 0 unconnected) — SWDIO/SWCLK/U5_NRST/U5_UART_TX at
  TP1 (55,30), power rails at TP2 (76,47), S3_EN/S3_BOOT/S3_UART at TP3
  (46,26), U5_UART_RX at TP4. NOTE: an earlier scan-based alarm that
  SWD was inaccessible was a tooling artifact (libraryless footprints
  with empty names were invisible to the scanner) — the access is real.
  Pads are small (0.9x0.8 mm); fine probes required.
- USB-C zone: CC1/CC2 each 5.1k to GND (R1/R2), all four VBUS pins to
  VIN_RAW, A6/B6+A7/B7 data pairs correctly tied, SBU correctly NC,
  shield grounded, USBLC6-2SC6 flow-through correct (CONN pins 1/3,
  protected pins 6/4, VBUS pin 5), SMAJ5.0A TVS + polyfuse input.
- Microphone: SPH0641LU4H-1 pads match verified pinout exactly:
  1=PDM_DATA, 2=SEL to GND, 3=GND, 4=PDM_CLK, 5=SENSOR_3V3.
- I2C: R5/R6 4.7k pull-ups on both lines; no address conflicts among
  SHT40/HP203B/BH1730/RX8900CE.
- S3 bootstrapping: EN has R7 pull-up + C34 delay, GPIO0 R8 pull-up,
  GPIO45/46 strap pull-downs present; blank-chip USB download available
  via the USB-C port.
- Crystal: 40 MHz with 18 pF load caps; RTC documented verified.
- Charger: CN3165 ISET/NTC/CHG_STAT correct; ideal-diode ORing, TVS,
  polyfuse chain correct.
- Radio modules: pin mappings per symbol+footprint verification already
  recorded in PIN-MAP.csv; U9 RF pad geometry confirmed consistent with
  the J9 antenna connector position.

Residual risks that genuinely require physical measurement (cannot be
closed by inspection): power-rail noise under load (documented decoupling
distances), RF tuning/EMC, firmware bring-up, and mechanical fit.

# EcoCell v3.2 production-hardening checkpoint

The hardened candidate and regenerated engineering-prototype package are
installed in the repository working tree. No commit or manufacturing order
has been made. This is not certification or production-volume approval.

## Current candidate and router

- The 0.40 mm MainPower FreeRouting run and one continuation were imported
  into isolated copies. The continuation left four open connections; a
  targeted legal escape/reroute pass completed those nets and corrected four
  sub-0.10 mm trace fragments.
- The verified candidate is installed at
  `hardware/release/v3/electrical/ecocell-v3.kicad_pcb`. The prior routed
  board is preserved as
  `hardware/release/v3/electrical/.pre-silkscreen-polish-20261207.kicad_pcb`;
  the earlier pre-hardening board is preserved separately.
- The pre-substitution board had a completely clean DRC. Silkscreen
  warnings were removed by moving only colliding reference fields
  to F.Fab and moving the L1 outline segments that crossed the power test
  pads to F.Fab. A project-local derivative of the inductor footprint now
  matches those edits, eliminating the last footprint-copy warning.
- Full schematic-parity DRC is completely clean: 0 warnings, down from 156.
  The schematic now documents every reserved no-connect pin (102 previously
  undocumented IC pads on U5/U9/U15 were added with no-connect markers), and
  the board carries KiCad-native `unconnected-(REF-Name-PadN)` single-pad
  nets on those pins. Connector mounting tabs and fiducial pads are netless
  copper, matching the standard KiCad flow; their former bridging dummy
  tracks were removed. `tools/pcb/audit_v3_parity.py` is now a regression
  gate that fails on any new parity warning. This is machine consistency,
  not datasheet or peer-review sign-off; reserved silicon pins still require
  review. The complete report is preserved at
  `electrical/drc-parity-report-all.txt`.
- The routing/export power-width gate passes. Controlled BOM and JLCPCB CPL
  match all 115 candidate placements and coordinates.
- The current fab ZIP is the post-substitution package whose SHA256 is
  recorded in the substitution section above; the pre-substitution zip
  must not be used.
- The repository release checker passes its package-boundary checks and
  explicitly reports that physical evidence is still blocked.
- ERC now has 0 errors and 0 warnings. `gen_v3_sch.py` emits the project
  `gen.kicad_sym`, symbol table, and footprint table; generated footprint
  references now resolve to standard or project-local libraries. A controlled
  `REFERENCE-MAP.csv` normalizes legacy component aliases to numeric KiCad
  reference designators across the schematic, PCB, BOM and placement files.
  The release checker requires these inputs and custom footprints.
- The netlist and schematic PDF were regenerated from the current schematic.
  The previous netlist-export annotation warning is resolved; all 124
  schematic references are unique and numerically annotated. DNP and excluded
  BOM flags now agree for C42/C43, TP4, and the fiducials.
- Installed the official KiCad 10.0.8 3D-model package user-locally after
  verifying its Arch signature. The exporter now discovers that local library;
  the STEP is about 9 MB and includes standard models. Fourteen component
  models remain unavailable (including L1, U9/U12/U14/U15/U16/U17/U18,
  MK1, J2-J5, and U10), so STEP/enclosure fit is still not sign-off evidence.
- `make test` passes all Scheme checks plus the Python/release checks. A forced
  U5 target rebuild with local Arm GNU 14.2 passes (18,976 bytes text, 24 data,
  13,368 BSS); the Makefile auto-discovers this toolchain.
- ESP-IDF 5.4.1 target build for the current S3 engineering firmware passes.
  `firmware/s3/build/ecocell-s3.bin` is 219,376 bytes
  (SHA256 `3a80d23e00428a2ac802c237f56f6e047632418d009e8d9a1100e22c2ca29ea1`).
  It has not been flashed or validated on hardware; this does not convert the
  bare ESP32-S3 candidate into the intended certified module-based sale design.
- `tools/pcb/import_v3_ses.py` now reuses existing GND zones when continuing
  a route; removing/rebuilding zones in one pcbnew session invalidated SWIG
  shape handles on this KiCad build.

## Layout-quality audit (tools/pcb/audit_v3_layout.py)

Advisory geometric audit beyond DRC; run output feeds the pre-order review:

- RF feedlines are very short and single-layer-ish: S3_RF_IN 9.4 mm,
  S3_RF 13.0 mm, LORA_RF 3.8 mm, GNSS_ANT 4.8 mm, all 0.12 mm — acceptable
  for first articles with external IPEX antennas; matching/tuning is a
  bring-up measurement item (C42/C43 DNP tuning footprints exist).
- USB is full-speed only (device is the ESP32-S3 native USB). Pair skew is
  0.7–2.1 mm per segment; the ESD-segment path is long (~53 mm) but
  full-speed USB is tolerant. No high-speed impedance control is required.
- Decoupling is a known first-article compromise: worst SYS_3V3 pin-to-cap
  distance is 14.9 mm (U5 pin 84); camera rail caps sit 11–18 mm from the
  J5 connector pads. A solid GND pour covers the board; first-article
  bring-up should scope rail noise. v3.3 improvement: place per-pin 100 nF
  caps tight against the U5 VDD ring and the camera rails at J5.
- CAM_D length spread 7.8 mm and SDMMC spread 10.5 mm are irrelevant at
  these interface speeds; documented, not timing closure.
- 20 GND stitching vias serve the two full-board pours; reviewers may add
  stitching in open areas if EMC or pour-neck measurements demand it.
- All antennas are external via IPEX connectors — there are no PCB trace
  antennas, so no copper antenna keepouts are required. The vestigial
  User.Comments "ANTENNA KEEPOUT" notes were corrected to describe the
  external antenna feedlines.

The package is suitable for an engineering first-article evaluation only.
Do not treat DRC/package validation as evidence of RF, regulatory, thermal,
power, enclosure, or field reliability.

## Current hardening work in the tree

- The generated schematic uses physical pad numbers and reflects the
  corrected ideal-diode OR, TPS22918 load switches, charger/PG status pins,
  USB ESD path, camera LDOs, SD pull-ups, and external analog buffer path.
- U5 pin 43 is `CHG_STAT` on PA7, pin 47 is `PWR_PG` on PB1, and pin 69 is
  `LIGHT_INT` on PB10. The sensor/RTC I2C bus remains on always-on SYS_3V3.
- The U5 firmware now calibrates its ADC, uses INA180A4 gain 200 and a 20 mΩ shunt, reads the
  actual charger-status GPIO, and defaults the TPS22918 enables off until the
  power-good and battery checks pass.
- U5 newlib hooks now route stdout to the initialized debug UART, bound heap
  growth below the reserved stack, and make the ELF load segments non-RWX.
- BOM-CONTROLLED.csv and the JLCPCB BOM are the current purchasing sources.
  C42/C43 are DNP RF-tuning footprints and must be omitted from BOM/CPL.
- The fab exporter includes surface-mount J-prefixed connectors in CPL and
  filters explicit DNP footprints.

## JLCPCB quote-flow validation (2026-12-07, live session)

- Gerber zip accepted by JLCPCB: "Detected 2 layer board of 80x110mm" —
  correct. Assembly enabled; the BOM processed with **49/49 grouped lines
  matched** to JLC/LCSC parts. CPL placements render in the correct
  positions in JLCPCB's Component Placements preview.
- **Stock constraints found: J1 USB4105-GF-A-120 (C5184243) and MK1
  T5837/MMICT5837-00-012 (C6909259) are lead-time parts** at JLCPCB, not
  immediate SMT stock — J1: 1161 units but est. 24-day lead; MK1: qty 0 in
  fast-turn stock. The T5838 successor MMICT5838-00-012 (C7230692, same
  SMD-5P 3.5x2.7mm package family, 1.62-1.98V PDM) shows stock 3 with
  11-day lead at $2.13 — short of the 5+ needed and still lead-time
  constrained. Options at order time: accept the lead times, hand-solder
  these two parts (the LGA microphone is difficult by hand), or qualify
  in-stock footprint-compatible alternates. Stock rotates daily; recheck.
- CPL rotations are internally consistent (115/115 match board orientations;
  111 at 0°, J4/U9 at 180°, U_AFE1/U10 at 90°). In the preview, placements
  align with footprint positions; module U9 renders as a magenta placeholder
  (no JLC 3D model), so its rotation cannot be visually confirmed there.
  Final rotation confirmation remains part of JLCPCB's pre-production
  placement review, which the operator must inspect for J1 (USB-C), J4
  (microSD), J5 (FPC), U9/U15 (modules), and U5/U_S3 pin-1 orientation.
- JLCPCB adds two 5mm edge rails for assembly (board becomes 110x90mm in
  panel), which is normal but affects panelization/despaneling choices.

## Remaining gates

1. ~~Resolve warning-level schematic/PCB parity diagnostics~~ — done:
   parity is now clean (0 warnings) with native KiCad net naming; the audit
   script regression-gates it. Datasheet review of reserved NC pins remains
   part of the independent review below.
2. Obtain and verify the 14 missing component models and controlled v3
   enclosure CAD/drawings, then perform a mechanical interference/fit review.
3. Complete an independent RF/DFM/layout review before ordering.
4. Flash/bring up U5 and S3 firmware on first articles; test power, charging,
   USB, MCU boot, sensors, camera, radio, GNSS, audio, storage, and protection.
5. Complete measured RF/EMC and jurisdiction-specific regulatory testing;
   preserve these gates as open until evidence exists.

No production commit or push has been made. The design remains a first-article
candidate, not a certified or field-proven production product.
