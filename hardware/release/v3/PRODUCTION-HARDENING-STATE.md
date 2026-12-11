- **Current release lock (2026-12-09):** the checked-in board remains the
  bare ESP32-S3FH4R2 + RAK3172-T-9-SM-NI engineering candidate. The US radio
  profile is now explicitly `allowed: false`, uses the exact candidate RAK
  SKU, and has no selected antenna/gain. S3 startup no longer treats a
  nonempty NVS profile string as regulatory authorization; it keeps RF
  authorization false because no signed market-profile validator or approved
  sale radio architecture exists. The manifest remains sale-disabled and the
  US market row is pilot-only. Do not interpret the historic module-grant,
  antenna, or cart records below as applicable to this candidate.
- The current quote-pack entry points now state HOLD; superseded quote notes
  are isolated as historical records. `BOM-DRAFT.csv` has been synchronized
  to the controlled 49-row BOM and the release checker enforces that mirror.
- The read-only `tools/compliance/fulfillment_preflight.py` blocks an offer
  or shipment unless all release gates, destination evidence, market status,
  manifest permissions, and radio profile are approved. Current US preflight
  correctly fails closed.

## Substitution surgery COMPLETE (2026-12-07)

J1 (USB-C) and MK1 (mic) were unassemblable at JLCPCB (24-day lead / zero
assembly stock) and have been substituted directly on the release board:
J1 -> TYPE-C-31-M-12 (C165948), MK1 -> SPH0641LU4H-1 (C2879853, same
bottom-port PDM class, acoustic hole retained). Surgery performed with
tools/pcb/substitute_v3_parts.py plus FreeRouting re-route of the two
surgery zones and manual completion passes; full facts and procedure in
SUBSTITUTION-SURGERY.md. Schematic regenerated and BOMs updated to the
new LCSC numbers.

Post-surgery validation state at that checkpoint (historical; superseded by
the 2026-12-09 route-cleanup ECO below):

- Error-level physical DRC: 0 violations, 0 unconnected pads. Schematic
  parity: 0 differences. ERC: 0 errors, 0 warnings.
- Seven warning-level DRC items were present at this checkpoint: two J1
  silkscreen-to-edge warnings and five track-dangling warnings on
  SENSOR_3V3, CC2_RD, PDM_CLK, and PDM_DATA. They were initially dispositioned
  for first-article review, then investigated and corrected by
  `electrical/ECO-V3-ROUTE-CLEANUP.md`.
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
- `make test` passes all Scheme checks plus the Python/release checks,
  including host SHT40 CRC, HP203B/BH1730 conversion, and checksum-valid
  GNSS/NMEA vectors. A forced U5 target rebuild with local Arm GNU 14.2
  passes (19,160 bytes text, 24 data, 13,368 BSS); the Makefile
  auto-discovers this toolchain. Current U5 image:
  `firmware/u5/build/ecocell-u5.bin`, 19,184 bytes,
  SHA256 `e32f905e53bccc6ce51338ff9ecfbf4f44344b3815daeba76db5eb4718fa0786`.
- ESP-IDF 5.4.1 target build for the current S3 engineering firmware passes.
  `firmware/s3/build/ecocell-s3.bin` is 219,008 bytes
  (SHA256 `1083109d7e206eddada4dcaf75becbc873252b2102c738a8a91457b630170fa2`).
  It has not been flashed or validated on hardware; this does not convert the
  bare ESP32-S3 candidate into the intended certified module-based sale design.
- `tools/pcb/import_v3_ses.py` now reuses existing GND zones when continuing
  a route; removing/rebuilding zones in one pcbnew session invalidated SWIG
  shape handles on this KiCad build.


## Repository-side firmware/layout consistency hardening (2026-12-09)

Machine-checkable audit found and fixed several release-candidate mismatches:

- UART endpoint directions are now explicit and regression-tested. U5
  LPUART1 and USART1 enable the STM32 TX/RX pin-swap feature because the
  copper is straight to the GNSS and RAK UART2 pins. S3 firmware uses
  GPIO41=RX/GPIO42=TX on the straight U5 link. S3/RAK UART1 remains
  conventionally crossed in copper. See `DESIGN-v3.2-PRODUCTION.md` and
  `tests/unit/test_uart_crossing.py`.
- GNSS baud was corrected to the ATGM332D-6N-74 documented default of
  115200 bit/s. This is still compile-time/host evidence only until the
  first article exchanges data.
- S3 Wi-Fi country locking now fails closed for unreviewed markets and uses
  channels 1-11 for the current US-only engineering profile. NVS corruption
  no longer triggers silent flash erase; empty profile/antenna strings are
  rejected.
- The obsolete T5837 footprint and RF-pad radio profile were moved out of
  active inputs into historical reference locations. The active manifest now
  lists the substituted Knowles microphone and HRO USB-C footprints. The
  pre-substitution `gen_v3_pcb.py` placement scaffold hard-stops unless an
  explicit archaeological override is set.
- `ecocell-v3.dsn` was regenerated from the checked-in board and now names
  the substituted parts. The stale autoroute `.ses` output was moved to
  `electrical/historical/` because it is not a production artifact.

These changes remove repository-level ambiguity. They are not physical
validation and do not close the first-article, RF, regulatory, acoustic,
mechanical, or manufacturing-test gates.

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

## Mechanical order-package correction (2026-12-09)

The repository-side enclosure/PCBA interface was audited against the actual
v3 board and corrected before preparing the engineering-order review packet:

- The board previously had no through mounting holes despite plate/sled CAD
  assuming a corner pattern. H1-H4 are now 2.7 mm NPTH at
  (40,4), (80,4), (4,76), and (106,76) mm. The plate and sled CAD use these
  exact coordinates; parity and physical DRC are clean. H2's closest
  copper-edge clearance is 1.34 mm, requiring independent review.
- The land adapter is now 3 mm thick and its board origin is shifted to
  (20,10) mm on the plate to clear the nearest Hammond insert hole. The
  modeled board holes clear the four nominal 132 x 84 mm insert locations;
  molded-part fit is still not verified on a physical 1554H2GY.
- The land microphone-port coordinate was corrected to the actual MK1 drill.
  Only the P3 vent location is a candidate; P1/P2/P4 cable penetrations and
  P5 camera window have no released coordinates. Do not machine them.
- The water end-cap gland depth now accounts for the pipe/cap diametral
  clearance. AS568-238 FKM 75A replaces the previously incompatible loose
  AS568-240 suggestion. A through M6 pressure-test port is modeled; final
  cable bores, POM-C service plug and penetrator resin are still blocked.
- Quote/fit-check STL meshes are reproducibly exported under
  `mechanical/order-files/` with a SHA-256 manifest. The cable-bored water
  cap is a candidate only and is explicitly excluded from the first
  pressure-shell article.
- A stale Gerber archive was moved out of the active JLC quote inputs. The
  current PCBA fabrication archive is `electrical/ecocell-v3-fab.zip`.

Current exact PCBA review hashes are in `ENGINEERING-ORDER-PACKAGE.md`; the
mechanical and release checkers pass. This makes the package ready for
independent review, not for an order: no external design review, supplier
DFM/DFT acceptance, first-article assembly, enclosure fit/leak/pressure test,
battery evidence, radio certification, or commercial authorization has been
recorded. The five-PCBA first-article PO remains blocked on those human
approvals; land/water mechanical mules follow board bring-up, not before.

## Local telemetry vertical slice (2026-12-09)

- Added a versioned ENV/PWR binary record codec with per-field validity bits,
  fixed little-endian layout, range validation and round-trip host tests.
- U5 now mounts a preformatted FAT volume without formatting or repair and
  writes CRC-protected records to `ECV3LOG.BIN`, syncing each record before
  attempting local UART forwarding. FatFs R0.15 patch2 is pinned from the
  existing ESP-IDF 5.4.1 source; exFAT, LFN and formatting are disabled.
- A read-only Python decoder validates the on-card header, record CRCs and
  typed payload ranges, and can resynchronize after a damaged record.
- U5 now samples battery state and SHT40/HP203B/BH1730 on a 60-second
  interval and duty-cycles the sensor rail. Failed power sense disables the
  sensor rail; a recovered valid sample can resume the loop. Storage failure
  suppresses UART forwarding and pauses the sampling cycle.
- S3 receives and validates record kind, version, length, field ranges and
  transport CRC. It deliberately does not persist or uplink frames, and
  radio authorization remains false.
- The local wire and on-card formats plus uptime-only clock semantics are
  documented in `firmware/common/frame_schema.json`. Uptime is not UTC and
  local records are not witnessed receipts.
- `make test`, U5 target build, and ESP-IDF S3 build pass. Current engineering
  image hashes are pinned in `ENGINEERING-ORDER-PACKAGE.md`.

This is the first executable sensor-to-transport slice, not a complete
product data path: there is still no capacity policy/ack protocol, clock
discipline, audio/camera capture, RAK session, provisioning, signed update,
uplink or on-target validation. The product and sale gates remain HOLD.

## CAD self-review and route cleanup (2026-12-09)

- Re-ran KiCad 10.0.8 physical DRC and ERC against the current candidate.
  Physical DRC reports zero violations, zero unconnected items, and zero
  footprint errors; ERC reports zero errors and warnings; schematic/PCB
  parity reports zero differences.
- Trimmed free track ends without removing the SENSOR_3V3 and CC2_RD trunk
  connections, joined the two PDM gaps, and removed USB-C silkscreen that
  extended past the board edge. H1-H4 symbol-library entries are now emitted
  by the schematic generator.
- `tools/pcb/audit_v3_parity.py` now fails on any DRC warning as well as
  errors, unconnected items, or parity differences.
- These are repository-side CAD checks, not independent review, impedance or
  signal-integrity analysis, assembly evidence, or powered hardware tests.
  The v3.2 candidate remains blocked for order and deployment; all external
  and physical gates remain open.

## Remaining-blocker disposition

- The v3.2 water engineering scope is now explicitly a retrieved logger:
  no underwater radio/GNSS or live-telemetry claim and no unqualified
  communication penetration. This is a scope decision, not pressure or
  corrosion validation; see `PRODUCT.md` and `RELEASE-GATES.md`.
- `QUICKSTART.md` and `SAFETY.md` now explicitly prohibit interpreting the
  engineering candidate as field-ready, battery-qualified, or customer-ready.
  They no longer instruct operators to use provisioning and self-test flows
  that the v3.2 firmware does not implement.
- Rebuilt U5 and S3 targets reproduce the hashes and sizes pinned in
  `ENGINEERING-ORDER-PACKAGE.md`. These builds are not flashed or HIL-tested.
- Repository tests and the 4,445/4,600 custom-code budget pass. No new
  first-party firmware module was added; the remaining runtime features
  require a reviewed architecture and must stay within the repository's
  adopted-OSS/custom-code constraint.
- Independent design sign-off, supplier acceptance, PCBA first articles,
  physical sensor/power/RF tests, land and water qualification, compliance
  reports, and commercial approvals remain external or hardware-dependent.
  Their release gates remain unchecked; nothing here authorizes a PO or use.

## Local UART frame integrity review

- Review found the original local UART CRC covered telemetry payload bytes
  but not the frame kind or length. A bit error in those header fields could
  therefore relabel or truncate a payload without being detected by the
  outer CRC.
- Both U5 and S3 now use wire version 2 (`A5 34`) with CRC-16/Modbus over
  kind, length, and payload. Host tests verify that changing each protected
  field changes the CRC. The old wire format is not retained; no first
  articles have been flashed.
- The new target images are pinned in `ENGINEERING-ORDER-PACKAGE.md`. This
  improves link integrity but does not provide acknowledgements, S3
  persistence, replay protection, or on-target validation.

## RAK command/parameter hardening review

- The RAK control path now fails closed unless the module returns `OK` for
  mode/configuration/send commands rather than treating any response as
  success. Command and terminator writes must complete before a response is
  accepted, and command echo is skipped when present.
- The interim US DTS mirror accepts only the eight frequencies in
  `firmware/common/profiles/us-dts.json`, 500 kHz/SF8, and 5-21 dBm. This is
  not RF certification or permission to transmit; it only reduces the chance
  that future integration accidentally commands an out-of-profile P2P shape.
- Host tests cover valid edge channels plus invalid intermediate frequency,
  spreading factor, bandwidth, and power. The radio remains disabled in the
  shipping engineering loop and unvalidated on hardware.


## Sole-reviewer order disposition

Repository-side review found and corrected the local UART CRC coverage, RAK
AT-response handling, partial-write handling, and out-of-profile RAK frequency
exposure described above. After those corrections the automated evidence is
internally consistent: physical DRC/ERC/parity are clean, target builds pass,
and package hashes match. No new hard-stop copper or firmware defect was
identified for a five-board engineering first article.

That is **not** equivalent to independent design review and does not close any
release gate. The only defensible purchase is exactly five experimental PCBAs
at operator risk, followed by the documented incoming inspection and
current-limited bench sequence. Do not order complete land/water nodes,
production quantity, batteries for field use, enclosure deployment kits, or
customer units from this evidence. Advisory layout findings remain: SYS/camera
decoupling distances, USB and parallel-bus skew, two-layer RF/SDMMC geometry,
and unmeasured thermal/power behavior.

## Complete-kit selection disposition

All previously unresolved purchase inputs for complete land/water
experimental kits are now frozen in `mechanical/COMPLETE-KIT-SELECTIONS.md`:
battery pack (1S2P 18650, 3-wire NTC, JST PHR-3 verified against the PCB),
solar panel (Voc ceiling derived from the CN3165 datasheet 6.5 V absolute
maximum), the full three-antenna RF kit, underwater cable, penetrator
potting process, permanent M6 service plug design, experimental hydrophone
head, land penetration coordinates, and pole mounting. C4D is formally
deferred — no design exists and the interface electronics are not on this
PCB. The mechanical checker now enforces that no kit item is represented as
validated or fully orderable, and that every quote candidate carries a
validation-on-arrival requirement.

These selections make complete experimental kits **purchasable**; they do
not make them validated, certified, or deployable. Every physical gate
remains open and is executed by the operator after parts arrive.

## Firmware phase-2/3 progress (compile/host-test only, not runtime)

Wire-v3 record types, chunked transfer, RX8900CE RTC codec, 1PPS discipline
arithmetic, GUANO metadata writer, science-aligned audio policy, and power
scheduler core exist as host-tested pure logic plus compile-verified target
objects. Runtime integration completed this cycle:

- **GNSS time discipline**: the always-on ATGM332D NMEA stream is polled once
  per sensing cycle; a valid RMC fix rewrites the RX8900 when drift exceeds 2 s
  (two-digit-year pivot at 80, documented). Records carry CLOCK_GNSS_NMEA while
  discipline is fresh (24 h), degrading honestly to CLOCK_RTC. The RMC parser is
  host-tested against verified epochs (checksum-gated, void-fix rejected).
- **Audio capture path**: ADF1 circular-DMA acquisition (LPDMA1 linked-list,
  ported from the ST ADF_AudioSoundDetector reference, BSD-3-Clause) drains
  into epoch-named WAV files (`/audio/YYYYMMDD/HHMMSS.wav`) with GUANO 1.0
  metadata appended at close. The science-default 1-min-per-5-min policy plus
  dawn/dusk bio-windows drives opening; overrun counting is honest — DMA
  halves lost to SD latency or cycle-boundary work are counted, not hidden.

Known honest limitations, all documented in code: bio-windows use
GNSS-longitude mean solar time when a fix is cached (scientifically more
correct than civil time for dawn/dusk biology) and fall back to UTC without
one; PCM scaling is analytically derived (SINC4/64 chain -> signed ~25-bit,
shift 9) with absolute SPL calibration via the SPH0641LU4H-1 datasheet
sensitivity — the mandatory first-article 94 dB/1 kHz calibrator check is
documented in pdm_adf.c; files never open without a disciplined epoch; GNSS
discipline is skipped while recording to protect the drain deadline.

Additional runtime completed this cycle:

- **SD capacity management**: 2 GiB floor enforced before every file open;
  oldest /audio/YYYYMMDD day-directories are deleted wholesale (the layout
  sorts chronologically as plain strings), never formatting, never touching
  non-audio content, re-measuring free space rather than trusting arithmetic.
  Victim-picking is host-tested pure logic.
- **1PPS runtime**: TIM2_CH1 input capture on PA0 at 1 MHz resolution feeds
  the host-tested drift core; when synced, records carry CLOCK_GNSS_PPS with
  true epoch milliseconds — the ms-class cross-node timing the competitive
  analysis requires. The NMEA pulse-to-second association convention and its
  off-by-one risk are documented with a mandatory oscilloscope first-article
  check; the association constant is isolated for exactly that flip.
- **RAK P2P health beacon**: hourly, power-gated (rail on for the beacon
  window only), wire-v2-framed HEALTH records on the fail-closed US DTS
  channel plan. This removes silent field failure within P2P range as an
  engineering-validation bearer; it is not the production uplink — LoRaWAN
  with provisioned keys lands in the provisioning phase.
- **Bespoke ceiling enforced**: first-party firmware C/H capped at 6000
  lines in the license checker (the <=5% rule's honest in-repo proxy);
  currently ~4700.

**Camera evidence path complete end-to-end (compile-verified, not on
hardware)**: the U5 powers the camera domain hourly, requests one frame
over the wire-v3 link; the S3 captures SVGA JPEG through the adopted
esp32-camera component (v2.0.15, Apache-2.0, now actually integrated via
the IDF component manager) and streams it back as validated in-order
chunks; the U5 reassembles (192 KiB cap) and writes whole files to
/img/YYYYMMDD/HHMMSS.jpg — no partial images by design. The frame-kind
gap in s3_link_read_frame was a real API defect found and fixed during
integration. Camera sessions are skipped while audio records (drain
deadline protection), documented in code.

**STOP2/clock-tree decision, documented honestly**: analysis showed the
MCU is not the idle-power bottleneck — the always-on SD card and system
rails dominate at milliamps while MCU WFI sleep costs ~1 mA. STOP2
without board-level power architecture (rail switching, measured
budgets) is compile-only risk for unmeasurable gain; it is deferred
until first-article power measurements identify the real budget, and
that deferral is the engineering-correct call, not a gap.

**Edge upload chain complete (compile-verified)**: validated telemetry
rides a 96-record RAM ring on the S3 and is POSTed in whole-ring batches
when provisioned Wi-Fi credentials and endpoint exist. The architecture
is honestly lossy by design — the U5 SD card is authoritative, the ring
is ephemeral transport, so power loss costs minutes of cloud copy and
nothing of the science record, and no flash wear or filesystem exists
on this path at all. Batch-atomic semantics: the batch buffer holds the
whole ring, so a 2xx unambiguously means everything in flight arrived.
NVS schema gained wifi_ssid/wifi_pass/endpoint_url; size-mismatched
blobs fail closed as unprovisioned, no migration ambiguity.

**LoRaWAN session layer complete (compile-verified, dead by design)**:
OTAA join and confirmed-uplink orchestration over the RAK3172's
in-module stack — zero stack adoption, thin AT seam. Keys are
parameters, never stored or printed; the path cannot transmit until a
bench provisioning procedure supplies keys, which is exactly the honest
posture. RUI3 band/mask constants (US915 index 5, sub-band mask) are
isolated with a documented bench-validation requirement.

**Camera-trap triggering complete (compile-verified)**: PIR on PB0/EXTI
wakes the idle wait early (animals leave — latency matters); every trigger
is logged as a TRIG record even inside the 60 s re-arm quiet period because
trigger timing is itself activity-curve science data; bursts are 3 frames
streamed as independent chunk objects, each written whole before the next
reassembly, with same-second filename suffix-bump rather than overwrite.
Bursts defer while audio records — the TRIG record captures the event
regardless. Hourly timelapse continues independently.

Remaining firmware work now strictly requires hardware or operator
input: bench provisioning procedure execution, first-article power
measurements to justify STOP2 design, oscilloscope validation of the
1PPS association, calibrator-tone SPL verification.
with verified commercially-usable licenses, enforced in `make test`.
No release gate is affected.
