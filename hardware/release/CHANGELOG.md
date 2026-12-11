# EcoCell Ocean — Release Changelog

## unreleased — R0 closed as rejected/superseded

### 2026-12-09 — ESP32-S3 programming-access reference ECO

- Implemented `tools/pcb/eco_debug_access.py` in the authoritative copper:
  module pad 27 is now the `IO0` net; bare 1.0 mm `TP_EN` and `TP_BOOT`
  service test pads expose EN and GPIO0/IO0 with DRC-clean routed copper. The
  pads are excluded from the BOM and placement file because they are PCB
  features, not assembled parts.
- Updated `BRING-UP.md` and added `electrical/ECO-DEBUG-ACCESS.md`. The
  regression checker now requires the test-pad nets and copper continuity.
  Current parity is 122 components / 385 connected pads.
- This removes direct module-pad probing for bench service only. It does not
  create or validate a production programming fixture, connector, ESD
  strategy, or CM test process; R0 production remains rejected/superseded.


### 2026-12-09 — TP4056 pack-temperature/current reference ECO

- Implemented the charger safety architecture correction in the authoritative
  copper with `tools/pcb/eco_tp4056_temp.py`: `J_BAT` is now a 3-pin XH
  connector with pin 3 as the pack-NTC input; added `R_NTCU=4.75k` from
  charger `VIN` to `NTC`; changed `R_NTC` to 44.2k; reduced `R_PROG` to 5.6k
  (about 0.196 A nominal). The battery ground pin uses a solid plane
  connection because thermal relief starved at the congested connector.
- Regenerated the PCB-derived schematic/netlist. The regression checker now
  requires the TEMP divider, pack-NTC input, values, and copper continuity.
  Parity at that step was 120 components / 382 connected pads.
- Added `electrical/ECO-TP4056-TEMP.md` with the nominal threshold calculation
  (about 0.32 °C cold / 45.4 °C hot for the specified 10k/B3977 thermistor)
  and the physical measurements required before any experimental charging.
- Updated the controlled BOM and harness: 53 BOM lines / 107 PCB parts,
  `J_BAT=B3B-XH-A`, and an offboard Vishay `NTCLE100E3103JB0` reference
  thermistor candidate. The BOM exporter/checker now supports multiple
  offboard references rather than hard-coding the pump diode.
- This is still a reference correction on a rejected/superseded R0 board,
  not charger approval or production release.


### 2026-12-09 — Ocean R0 production program rejected and superseded by v3

- Closed the Ocean R0 production-release program by engineering rejection,
  not approval. Added `electrical/OCEAN-R0-DISPOSITION.md` documenting the
  design-level reasons: originally unsafe/incomplete pack-temperature architecture (now reference-corrected but unvalidated),
  power-stage and decoupling geometry requiring relayout, EOL microphone,
  uncontrolled CdS/pump parts, missing product inputs, and inadequate
  programming access.
- Rewrote `electrical/PRODUCTION-READINESS.md` so the 13 former gates are
  closed as rejected/reference/superseded rather than left ambiguously open.
  This is not production approval and must not be used as evidence for v3.
- Reclassified the 10 former BOM HOLD rows as `SUPERSEDED`; the underlying
  technical objections remain in their notes. The R0 BOM is a historical
  reference, not a quoteable or buildable BOM.
- Updated the release README and fabrication checker so package integrity is
  still verified but the production state is explicitly reported as
  superseded/rejected. `--require-production` now fails for this package
  even when no legacy HOLD rows remain.
- Added `v3/OCEAN-SUCCESSION.md` mapping which R0 blockers are architecturally
  addressed by v3.2 and which physical/external gates remain open there.

## unreleased — R0 in progress

### 2026-12-10 — TP4056 charge-enable copper ECO

- Implemented the routed TP4056 `CE` correction in the authoritative PCB:
  removed the local `U_CHG.8`-to-GND escape, reassigned `U_CHG.8` to `VIN`,
  and added a DRC-clean 0.20 mm outer-layer connection with two through
  vias to the existing `U_CHG.4`/`VIN` copper. Charger placement did not
  change.
- Regenerated the PCB-derived schematic and netlist. Verification after the
  ECO: PCB DRC 0 violations / 0 unconnected pads, schematic ERC 0 errors /
  0 warnings, and parity at that step passed 119 components / 379 connected pads.
- The correction is routed, not approved: independent pinout/layout review,
  CM acceptance, serialized first-article validation, and the separate
  charger TEMP/pack-protection/current/thermal safety holds remain open.

### 2026-12-10 — prototype-package hardening

- Reconciled the controlled Ocean BOM to the routed PCB's current
  references, values, and footprints; replaced stale amplifier, switch,
  MCU, and pressure-sensor entries. Production-risk items remain explicitly
  marked HOLD/REVIEW rather than being presented as approved substitutes.
- The BOM exporter now checks exact PCB coverage and exports manufacturer,
  MPN, assembly side, and status data. Bare PCB test pads are no longer
  represented as hand-soldered components.
- Corrected harness connector families and pin maps against the PCB, and
  added a machine-checkable connector-map regression check.
- Fabrication export now regenerates top/bottom assembly drawings, bundles
  the review and test documents, validates BOM/CPL/manifest/ZIP contents,
  and refreshes the release checksum manifest.
- Production disposition remains HOLD. No PCB copper changes or unsafe
  programming-interface retrofit were promoted; physical first-article
  validation and supplier approvals remain open.
- Rechecked the candidate BOM against manufacturer evidence: the 0603
  10 uF and 22 uF capacitors now use higher-voltage same-package candidates,
  while effective-capacitance checks remain on HOLD. Corrected the Molex
  104031-0811 microSD process note to SMT/reflow per its product spec.
- Updated microphone lifecycle guidance: the ICS-43434 last-time-buy date
  has passed, SPH0645LM4H-1 is also obsolete, and the active SPH0655LM4H-1-8
  is PDM rather than a drop-in for this I2S board.
- Separated `R_NTC` from ordinary 10 kΩ BOM resistors and documented that
  it is a fixed pull-down, not a battery thermistor. `J_BAT` is two-wire;
  charger/TEMP behavior and pack-level temperature protection are now
  explicit production holds. No board copper was changed.
- A datasheet pin audit found a hard charger defect: TP4056 `U_CHG.8` is
  active-high `CE`, but the released PCB ties it to GND and disables the
  charger. Added a hard production hold, BOM/DFM/bring-up warnings, and a
  parity-checker diagnostic plus a proposed ECO record preferring `VIN/VCC`.
  A trial route to `VBAT` introduced DRC violations and was discarded;
  release copper remains unchanged pending a reviewed, DRC-clean ECO.
- Added the lifecycle review to the fab archive and regenerated the BOM,
  drawings, ZIP, and manifests (27 archive files; 70 release hashes).

- Reconstructed `ecocell-ocean` electrical package after workspace loss:
  deterministic netlist emitter (`gen_ocean_sch.py`, 115 components /
  79 nets) and PCB generator (`gen_ocean_pcb.py`) rebuilt from session
  histories + remote salvage.
- Explicit keepout-aware placement: WROOM antenna keepout faces the top
  edge; connectors distributed across all four edges; passives under
  majors on the bottom side.
- U_CHG (TP4056): ESOP-8 footprint absent from stock KiCad libs —
  pin-compatible `SOIC-8-1EP_3.9x4.9mm` substituted pending MPN check.
- Router: signal nets + plane fanout stitched on a 0.5 mm raster with
  escape-via reservation, island post-attach, dead-copper cleanup.
- Release docs: README (levels, artifacts, ECO), TEST-PLAN,
  UNIT-TRAVELER, checksummed manifest.
- Generator self-heals to 0 unconnected / 0 DRC errors; Gerbers, drills,
  CPL exported and checksummed (fab/MANIFEST.sha256).
- **BMP390 fab-blocking defect fixed** — U_PRES was placed as
  `Bosch_LGA-8` (BME280 land pattern) with the BME280 pin convention;
  BMP390 is a 10-pin 2×2 mm LGA with a different pinout. ECO
  (`tools/pcb/eco_bmp390.py`, permanent record): correct project-local
  `EcoCell:BMP390_LGA-10_2x2mm` footprint, netlist repinned to
  `1/6/10=+3V3, 2=SCL, 3/5/8/9=GND (SDO low → addr 0x76), 4=SDA, 7=NC`,
  part relocated (102,59) → (109.5,58.5) into the open pocket east of
  the SCL/SDA/SD_CS stub field — the old site was unroutable without
  disturbing the U_ENV SCL bus-bridge via at (102.3,58.5). Fresh DRC:
  0 unconnected, 0 hard errors (declared fiducial deviations only).
- **Fiducials placed** (scope: assembly automation; reason: close the
  flagged R0 gap; risk: low — bare pads, no routing change). Three per
  populated side, `Fiducial_1mm_Mask2mm`. FID1/FID2 top + FID4/FID5
  bottom sit inside the U_MCU antenna-keepout far ends — declared
  deviation (no clean corner sites exist; ≥20 mm lateral from the
  antenna feed; RF-verify at bring-up). Third points FID3 (62,66) top,
  FID6 (100,66) bottom in copper pockets. DRC: 0 unconnected,
  0 errors; +8 keepout +2 courtyard findings, all expected/declared.
- **Mechanical package landed** (scope: pressure hull; reason: close the
  missing-CAD gate; risk: none to electrical artifacts). Parametric
  generator `tools/mech/gen_hull.py` → `mechanical/`: STEP (tube,
  endcap-dry/wet, assembly — quote-ready via cadquery), OpenSCAD
  source, STL previews, shared `dimensions.json`, MECHANICAL.md
  drawing. End cap: Ø118×12 flange / Ø103.7×20 plug, 2× AS568-244
  radial grooves, 6×M6 tie-rod retention, wet cap bores 1×M20 tether +
  3×M16 head glands. Flange set to 12 mm after the bending hand-calc
  showed 8 mm = ~1.5× POM-C margin at proof; 12 mm ≈ 3.5×.
- **DFM self-review** — `DFM-REVIEW.md`: board rules extracted from the
  PCB vs published Seeed/JLCPCB capabilities; all vanilla except
  0.15 mm annular ring (at-limit, called out) and the declared fiducial
  keepout deviation.
- **TCA9535DBT pinout corrected** — U_EXP's expander port map used a
  fictional pinout (I2C/GND on wrong physical pads; nets on pins
  25–27 of a 24-pin package). Netlist repinned to the verified
  DB-24 map, same scheme as the land node's U12 fix
  (`1=INT, 2=A1, 3=A2, 4–11=P00–P07, 12=GND, 13–20=P10–P17,
  21=A0, 22=SCL, 23=SDA, 24=VCC`; address pins grounded → 0x20,
  spare ports low): 1 = EXP_INT, 2/3 = A1/A2 → GND,
  4–11 = PIR_OUT/CHRG_ST/STDBY_ST/EN_CAM/EN_AMP/EN_ILLUM/EN_PLAY/
  CAM_RST, 13/14 = LORA_M0/LORA_M1, 15–21 spares+A0 → GND,
  22 = SCL, 23 = SDA, 24 = +3V3.
  Live board rewired: pad stubs re-escaped, multilayer weave rebuilt
  around U_EXP. Three GND pads on dense connectors/U_EXP set to
  solid zone connection (starved-thermal ECO). DRC: 0 unconnected,
  errors = declared fiducial-keepout deviations only. Same pinout fix
  applied to the land node (U12).
- **Microvias eliminated — standard-fab restored** — the rewire had
  briefly introduced seven blind/buried microvias (0.4/0.2 mm,
  HDI-class) in the U_EXP/FID3 pockets. All removed: four junctions
  now use ordinary 0.5/0.3 mm through-vias at re-probed sites, and the
  FID3-adjacent HYDRO_SIG junction threads the fiducial's 0.6 mm local
  pad clearance on a 1.35 mm center-distance rule (through-via at
  (61.1,67.05)); dead-end weave islands (ILLUM_5V, +5V, EXP_INT
  fragments) were deleted rather than bridged. Board is back to a
  through-via-only process: min via 0.5 mm OD / 0.3 mm drill
  (0.1 mm annular — at JLCPCB/Seeed standard-process limit),
  PTH+NPTH Excellon only, no blind-via drill files in the fab set.
  DRC: 0 unconnected, errors = declared fiducial-keepout
  deviations only.
- **Fiducial-keepout deviation resolved** — FID1/FID4 and FID2/FID5
  relocated out of the U_MCU antenna keepout: (11,9)/(54,9) →
  (10,78) lower-left / (111,14) upper-right, F+B pairs kept stacked.
  New sites verified clear of courtyards, mounting holes, and copper
  (0.6 mm pad clearance honoured; the GND pour refills around each
  pad). Spread per side: F (10,78)/(111,14)/(62,66),
  B (10,78)/(111,14)/(100,66). Two redundant same-net via pairs
  (GND at (92,23.5), +3V3 at (91.5–93.15,73)) collapsed — the +3V3
  junction re-bridged by a single through-via at (91.5,73.55).
  DRC: 0 unconnected, 0 errors; warnings only (silk/courtyard
  cosmetics + dead-end weave stubs).
- **Warning sweep** — cosmetic DRC findings cleaned to near-zero:
  ~150 dead-end weave stubs pruned (DRC-flagged leaf tracks, peeled in
  verified rounds), 2 orphaned vias removed, J_GPS pad 2 set
  to solid zone connection (starved thermal), all 9 silk overlaps +
  silk-over-copper + undersize U_PRES text fixed by repositioned
  references, fiducial designators hidden (bare pads).
  `gen_ocean_pcb.py` FIDUCIALS synced to the shipped positions; the
  release .kicad_pcb remains the canonical fab source.
- **Dangling stubs → zero** — the residual ~26 dead stubs turned out to
  be twin-stacked track duplicates left by the Specctra weave passes:
  16,677 exactly-coincident duplicate segments deduped, then ~1,100
  dead-end weave links removed by recursive leaf-peel (each tip peeled
  only after verifying its junction end stays connected; stops at
  branch points and pad/via/zone anchors). Final spurs removed at
  J_GPS.4 (PTH — B-side stub redundant), +3V3 In1 (60.75,66.0),
  UART1_TX In2 (24.0,43.35). DRC: **0 unconnected, 0 errors, 0
  warnings**. 981 through-vias, no blind/buried.
- **Quote bundle** — `electrical/ecocell-ocean-fab.zip` (Gerbers +
  drills + CPL + manifest).
- **Native schematic closed** — `ecocell-ocean.kicad_sch` regenerated
  from the shipped netlist by `tools/pcb/net2sch.py` (box symbols + net
  labels; netlist round-trip verifies 79/79 nets, 0 node diffs). Replaces
  the lost SKiDL source as the schematic artifact.
- **Assembly drawing** — `assembly/assy-top.svg` + `assy-bottom.svg`
  (F/B Fab+Silkscreen+courtyards) + `ASSEMBLY-NOTES.md`.
- **Mechanical, round 2** — `tray.step` chassis sled (board M3 pattern,
  96×200, slides in the Ø104 bore) and `float-ref.step` reference foam
  form; dome + tether gland called out as purchased parts.
- **BOM lifecycle check** — `BOM-LIFECYCLE.md`: **ICS-43434 + ICS-40730
  both EOL'd** (TDK PCN-000772, LTB 2026-06-15 NCNR); alternates are
  PDM-family → options documented. BME280 watch, BMP390 active/16-wk.
- **Land boards release rigor** — `hardware/pcb/`: fresh 0/0 DRC
  reports, MANIFEST.sha256 over the whole package, FAB-NOTES.md,
  node BOM enriched with MPNs, CPL convention documented.
- Open: supplier DFM sign-off + quote-backed BOM, CPL origin/rotation
  verify vs supplier pick file, mic-lane EOL decision (LTB buy vs PDM
  redesign), second-reviewer signoff, bring-up + environmental
  qualification.
