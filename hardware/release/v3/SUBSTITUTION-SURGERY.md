## OUTCOME (2026-12-07): COMPLETE. Surgery installed in the release tree; error-level DRC 0/0, parity 0, ERC clean; fab zip regenerated (SHA256 eb63d77c..1ec); JLC re-verified — both substitutes selectable, rotations confirmed. Remaining accepted warnings documented in PRODUCTION-HARDENING-STATE.md.

# EcoCell v3.2 — substitution surgery dossier (APPLIED 2026-12-07)

Purpose: turnkey-first-article substitution for the two parts JLCPCB cannot
assemble. All stock evidence verified live in the JLCPCB SMT-order flow
(draft "ecocell-v3-fab", pcbFileNo c5a9c93bf61b4d4d81bbf96eb9865d70)
on 2026-12-07 via the assembly Search Parts dialog — NOT the sales library.

## Verified stock facts (assembly pool, not sales stock)

| Ref | Part | LCSC | Assembly stock | Verdict |
|-----|------|------|----------------|---------|
| J1  | USB4105-GF-A-120 | C5184243 | 24-day lead | REPLACE |
| MK1 | T5837 (MMICT5837-00-012) | C6909259 | 0 — "No Result Found" in flow | REPLACE |
| J1 sub | TYPE-C-31-M-12 (Korean Hroparts) | C165948 | 239,714 + Select button | CONFIRMED |
| MK1 sub | SPH0641LU4H-1 (Knowles) | C2879853 | 5,259 + Select button | CONFIRMED |
| MK1 alt | MP34DT05TR-A (ST, top-port) | C2688664 | 236 + Select button | backup only |

Trap documented: LCSC sales stock != JLC assembly stock. T5837 showed
6,753 in the sales library but is genuinely unavailable for assembly.

## MK1 substitution: T5837 (7-pin custom) -> SPH0641LU4H-1 (LGA-5)

Both bottom-port PDM MEMS mics, 3.5x2.65mm class, 1.62-3.6V — SENSOR_3V3
compatible. SPH0641LU4H-1 pinout (Knowles datasheet + PCBKit agree):

  1=DATA (PDM out)  2=SELECT (tie GND = mic-low)  3=GND  4=CLOCK  5=VDD

New schematic wiring: 1->PDM_DATA, 2->GND, 3->GND, 4->PDM_CLK, 5->SENSOR_3V3.
Single-mic config: SELECT grounded, DATA asserts on falling clock edge —
confirm U5 ADF/PDM capture edge in firmware bring-up.

Footprint: Knowles_LGA-5_3.5x2.65mm copied into lib.pretty (KiCad stock,
descr references the exact part datasheet). The acoustic hole stays —
bottom port, VERIFY hole position vs datasheet port (0.325mm aperture,
current board hole 0.5mm drill at fp-local (-0.65, 0)).

## J1 substitution: USB4105-GF-A-120 -> TYPE-C-31-M-12

Same 16-pin USB-C logical pin naming — schematic mapping carries verbatim:
  A1/A12/B1/B12=GND  A4/A9/B4/B9=VIN_RAW  A5=CC1_RD  B5=CC2_RD
  A6/B6=USB_DP_CONN  A7/B7=USB_DM_CONN  A8/B8=NC(SBU)  SH=GND

Footprint: USB_C_Receptacle_HRO_TYPE-C-31-M-12 copied into lib.pretty
(KiCad stock Connector_USB). Geometry differs from USB4105 — shell tab
positions, pad row offsets. Local routing must be reworked; connector
sits at board edge (18, 77.68) — verify overhang/pick orientation.

## Surgery procedure (each step checkpointed, validate before write-back)

1. [x] Verify assembly stock for substitutes in live JLC flow
2. [x] Copy both footprints into lib.pretty
3. [ ] Verify mic acoustic-hole position vs Knowles datasheet port center
4. [ ] gen_v3_sch.py: update MK1 entry (5-pin Knowles) + J_USB entry
       (HRO footprint string), regenerate schematic, ERC 0/0
5. [ ] Board surgery script: swap footprints at same positions, rebuild
       local track stubs to new pad geometry (mic: PDM_DATA/PDM_CLK/
       SENSOR_3V3/GND; usb: VIN_RAW/GND/CCx/USB_Dx), verify no other
       nets/courtyard collisions in the two local regions
6. [ ] BOM-CONTROLLED.csv + JLC BOM: J1 -> C165948, MK1 -> C2879853;
       CPL unchanged (positions same, rotations recheck)
7. [ ] Full gates: DRC 0/0, parity 0, ERC 0/0, layout audit, fab zip
       regen, make test, git diff --check
8. [ ] Re-run JLC flow: confirm both parts selectable, re-do rotation
       preview (J1 rotation risk reopens — new footprint orientation)

## Execution-critical facts gathered (do not re-derive)

Board file format: KiCad 10 — pads carry `(net "NAME")` string-only,
NO net numbers. Footprint swap = replace footprint s-expr block, remap
pad net names, keep `(uuid ...)`/properties structure.

Positions (rotation 0, no flip): J1 at (18, 77.68), MK1 at (20, 56).

### USB-C geometry: near drop-in

USB4105 vs HRO TYPE-C-31-M-12 pad-local positions:
  signal row y: -3.68 -> -4.045 (0.365 shift); x within 0.05mm per pad
  A1 -3.2/-3.25  A4 -2.4/-2.45  A5/A6/A7/A8 identical  A9 2.4/2.45  A12 3.2/3.25
  B row same x/y behavior; SH tabs ~identical (+-4.32, -3.1/1.05)
  HRO also has 2 np_thru_hole alignment pins at (+-2.89, -2.6)
Pad names identical -> net remap trivially by name. Existing track stubs
likely land within or near new pads; expect minimal track rework.

### Mic geometry: Knowles LGA-5

Knowles pads (fp-local): 1(-0.8375,-1.304) 2(-0.8375,-0.482)
  3 GND custom (0,1.4325) 4(0.8375,-0.482) 5(0.8375,-1.304) — pad size 0.725x0.522
  acoustic hole np_thru_hole at (0, 0.77) drill 0.5 — same drill as today,
  port stays bottom-side; hole shifts slightly, still under mic. KEEP.
Net remap (old pin -> new pad): PDM_DATA->1, GND->2, GND->3, PDM_CLK->4,
SENSOR_3V3->5.  Tracks to rework: PDM_DATA, PDM_CLK, SENSOR_3V3 stubs +
GND (pads 2/3 overlap the old ground ring region, likely trivial).

### gen_v3_sch.py edits ALREADY APPLIED (inert until regeneration)

- MK1 entry -> SPH0641LU4H-1 5-pin, footprint EcoCell:Knowles_LGA-5_3.5x2.65mm
- J_USB entry -> HRO TYPE-C-31-M-12, footprint EcoCell:USB_C_Receptacle_HRO...
- mapping table updated. Syntax-checked. DO NOT regenerate the schematic
  until the board surgery is done in the same validation cycle — the tree
  must stay consistent (schematic and board swap together).

### Footprints already copied into lib.pretty

USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod, Knowles_LGA-5_3.5x2.65mm.kicad_mod
(both verbatim KiCad stock; fp-lib-table already covers lib.pretty as EcoCell).

### JLC draft state

Draft "ecocell-v3-fab" in the user's account: gerber validated, BOM processed
49/49, J1+MK1 rows broken/unselected (expected — being replaced). After
surgery: re-upload new fab zip + BOM + CPL, confirm both C165948/C2879853
selectable, redo rotation preview (J1 rotation risk reopens).

## Progress log (2026-12-07 late)

- tools/pcb/substitute_v3_parts.py IMPLEMENTED and syntactically validated.
  Tested on a copy: output board parses in KiCad 10, whole-file s-expr
  balanced, both footprints swapped, correct net names on all new pads.
- First post-surgery DRC (on copy): 59 violations + 3 unconnected, ALL
  clustered in the two surgery zones — exactly the expected fallout of
  stale track stubs overlapping/undershooting the new pad positions
  (solder_mask_bridge vs dangling stubs at J1 USB rows and MK1 pads).
- REMAINING (mechanical, scripted next):
  1. Delete stale track segments terminating inside old pad geometry in
     the two zones; extend/connect the 3 unconnected pads (inspect DRC
     list — likely mic SENSOR_3V3/PDM stubs + one USB row).
  2. Refill zones, re-run DRC to 0 violations/0 unconnected on the copy.
  3. Run parity + ERC + layout audit; then regenerate schematic+board
     TOGETHER (gen_v3_sch.py edits already in place — do not regenerate
     the schematic independently of the board swap).
  4. Install into release tree, regen fab zip/BOM/CPL, full gates.
  5. BOM substitution: J1 -> C165948, MK1 -> C2879853 (BOM-CONTROLLED.csv,
     quote-pack BOM.csv; CPL positions unchanged, rotations recheck in JLC
     preview — J1 rotation risk reopens with new footprint).
  6. Re-run JLC flow: confirm selectable, redo placement preview.
- Reproduce test state: cp release pcb to scratch, run
  `python3 tools/pcb/substitute_v3_parts.py in.kicad_pcb out.kicad_pcb`,
  then `kicad-cli pcb drc --severity-all`.
