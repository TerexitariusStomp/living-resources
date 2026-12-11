# EcoCell Ocean — Engineering Release

This directory is the manufacturing package for the ocean-capable EcoCell
node: pressure-rated submerged electronics body plus a minimal-signature
tether float (GPS, antenna, solar). One serialized design covers both the
tether-float and fully submerged-pod forms — the same node electronics,
deployment role chosen by firmware flags.

**Current disposition: Ocean R0 is CLOSED — rejected for production and
superseded by v3.** The electrical package is retained as a historical
engineering/reference package only. It must not be used for new production,
new prototype quoting, sale, or deployment. See
`electrical/OCEAN-R0-DISPOSITION.md` and
`electrical/PRODUCTION-READINESS.md`; active successor gates are in
`v3/RELEASE-GATES.md`.

## Release levels

- **Ocean R0 — rejected reference package.** CAD and manufacturing files are
  preserved for audit and comparison. The prior open engineering gates are
  closed by rejection/supersession, not by approval. R0 never established
  electrical operation, manufacturability acceptance, pressure rating,
  ecological benefit, or field performance.
- **Ocean R1 production build — cancelled.** No R1 or production build will
  be derived from this board. The successor electrical architecture is the
  v3 design under `hardware/release/v3/`.
- **v3 production — not approved.** v3 has its own open engineering,
  compliance, commercial, physical-validation, and release gates. Do not
  treat Ocean R0's closure as approval of any successor hardware.

## Configuration identity

| Item | Value |
|---|---|
| Board | `ecocell-ocean` — 120 × 90 mm, 4-layer (F.Cu / In1 GND / In2 +3V3 / B.Cu) |
| Electrical source | Routed `hardware/release/electrical/ecocell-ocean.kicad_pcb`; generated schematic/netlist and fabrication package derive from this board |
| Enclosure revision | Partial R0 concept — pressure-tube/end-cap CAD exists; float, dome, tether integration and test evidence remain open |
| Firmware revision | `firmware/node/main.py` as committed; image hash recorded per unit |
| Regional radio variant | `E22-400M22S` (433 MHz) or `E22-900M22S` (868/915) — one per build, declared |
| Approved suppliers | None recorded; R0 is rejected/superseded and its BOM is historical reference only |

## Regenerating the electrical package

```sh
python3 tools/pcb/gen_ocean_sch.py
kicad-cli sch export netlist --format kicadsexpr \
  -o hardware/release/electrical/ecocell-ocean.net \
  hardware/release/electrical/ecocell-ocean.kicad_sch
python3 tools/pcb/check_ocean_schematic.py
python3 tools/pcb/export_fab.py
```

`tools/pcb/gen_ocean_pcb.py` is a guarded legacy prototype generator. It is
not a release-board source and must not be used to overwrite the routed PCB.

## Release artifacts (retained for R0 reference)

| Artifact | Path / source | Status |
|---|---|---|
| Native KiCad schematic | `hardware/release/electrical/ecocell-ocean.kicad_sch` | **present** — PCB-derived connectivity record; parity is 122 components / 385 connected pads and ERC reports 0 violations; not a component-level design-authority schematic |
| Native KiCad PCB | `hardware/release/electrical/ecocell-ocean.kicad_pcb` | **canonical routed source** — current configured DRC reports 0 violations / 0 unconnected items; normal DRC ignores checks, and the all-rules audit is documented in `electrical/HARDWARE-SOURCE.md` |
| Gerbers + drill | `hardware/release/electrical/fab/ecocell-ocean/` | **present** — 4-layer Gerbers + NPTH/PTH drills; manifest checked |
| Board stack-up / fab drawing | `hardware/release/FAB-NOTES.md` | **present** — stack-up + CAM notes; fiducials placed clear of the antenna keepout |
| Controlled BOM | `hardware/release/electrical/ecocell-ocean-bom.csv` | **historical reference** — coverage is machine-checked; former HOLD rows are superseded, not approved |
| CPL | `hardware/release/electrical/fab/ecocell-ocean-cpl.csv` | **present** — exported from the PCB; supplier-side origin/rotation preview is still required |
| Assembly drawings | `hardware/release/assembly/assy-top.svg`, `assy-bottom.svg` | **present** — must be regenerated with the fabrication package and checked against the chosen assembler |
| Fab package | `hardware/release/electrical/ecocell-ocean-fab.zip` | **historical reference** — Gerbers, drills, BOM, CPL, and manifest; not for new builds or quotes |
| Harness drawings | `hardware/release/HARNESS.md` | **present** — connector pinouts + tether spec from the netlist |
| Mechanical CAD + STEP + drawings | `hardware/release/mechanical/` | **present** — tube + end caps quote-ready STEP + scad source + dimensioned notes; float/dome/tether unmodeled |
| Pressure/leak spec | `hardware/release/PRESSURE-SPEC.md` | **engineering targets only** — 0.4 MPa working / 0.6 MPa proof; material, groove, penetrator, and physical qualification evidence remain open |
| Test fixture spec | `hardware/release/TEST-PLAN.md` | **present** |
| Unit traveler / calibration record | `hardware/release/UNIT-TRAVELER.md` | **present** |
| Firmware image + hash | `hardware/release/firmware-image.json` | **partial** — source-tree hash recorded; reproducible cross-build pending |
| Release manifest + checksums | `hardware/release/manifest.json` | **present** |
| DFM/DFT review record | `hardware/release/DFM-REVIEW.md` | **self-review only** — supplier sign-off and a validated test fixture are not present |
| Production gate record | `hardware/release/electrical/PRODUCTION-READINESS.md` | **CLOSED — REJECTED/SUPERSEDED** — no R0 production PO is permitted |

No artifact may be silently replaced: any change goes through the ECO
procedure below and bumps the relevant revision.

## ECO procedure

1. Describe the change in `CHANGELOG.md` (rev, scope, reason, risk).
2. Regenerate affected artifacts from source — never hand-edit Gerbers,
   CPL, or the manifest.
3. Re-run DRC on the board and the repo checks (`make test`,
   `make check-custom-budget`); record results in the manifest.
4. Re-hash every shipped artifact into `manifest.json` and bump the
   package checksum.
5. A second reviewer signs off before the package is quoted to a fab.

## Honest-status notes

- The files are **not suitable for supplier review, new prototype quoting,
  production, sale, or deployment**. The board has never been assembled or
  powered. R0 is closed as rejected/superseded; do not treat DRC, ERC,
  parity, or checksummed fabrication files as physical or product
  qualification for either R0 or v3.
- Acoustic playback hardware (emit lane) is consent-gated in firmware
  and policy; no ecological effect is claimed from this package.
