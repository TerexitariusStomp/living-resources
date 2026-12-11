# v3 electrical release package

Current state: **installed engineering first-article candidate; production,
sale, and field deployment remain blocked**. The routed repository board and
fabrication outputs are synchronized. Physical DRC, ERC, and full
schematic/PCB parity are all clean (0 errors, 0 warnings).
See `../PRODUCTION-HARDENING-STATE.md` and `../RELEASE-GATES.md` for open
evidence gates.

Generated design artifacts:

- `ecocell-v3.kicad_sch` — generated electrical connectivity record from `tools/pcb/gen_v3_sch.py`; physical pin numbers and controlled net assignments are used
- `ecocell-v3.kicad_pcb` — installed routed v3.2 engineering candidate
- `ecocell-v3.kicad_pro` — KiCad project
- `ecocell-v3.net` — exported netlist
- `ecocell-v3.dsn` — current Specctra design export regenerated from the release PCB. The obsolete autoroute `.ses` result is retained only as `historical/ecocell-v3-autoroute-20261207.ses`; it predates manual completion/substitution work and is not a production artifact
- `ecocell-v3-schematic.pdf` — review rendering
- `ecocell-v3-cpl.csv` — generated component position file
- `fab/` + `ecocell-v3-fab.zip` — generated Gerber + Excellon drill set
- `../mechanical/ecocell-v3-board.step` — partial STEP assembly; 14
  components lack models, so it is not enclosure-fit sign-off evidence
- `../mechanical/step-export.log` — model-resolution diagnostics for that STEP
- `drc-report.txt` / `drc-report-all.txt` — error-level and physical DRC reports
- `drc-parity-report-all.txt` — complete warning-level schematic/PCB parity report
- `ECO-V3-ROUTE-CLEANUP.md` — DRC/ERC findings and the narrowly scoped route/silkscreen cleanup
- `PARITY-DISPOSITIONS.csv` — parity regression audit output (empty when clean)
- `erc-report.txt` — current schematic ERC report (0 errors, 0 warnings)
- `BOM-CONTROLLED.csv` — authoritative controlled part list; `BOM-DRAFT.csv` remains a compatibility mirror
- `PIN-MAP.csv` — physical pin assignments and remaining AF-verification status
- `CPL-REQUIRED.csv` — required placements vs generated `ecocell-v3-cpl.csv`
- `POWER-BUDGET.csv`, `NETLIST-REQUIREMENTS.csv`, `TEST-POINTS.csv`
- `SCHEMATIC-INTERFACE.md`, `PCB-CONSTRAINTS.md`, `DFM.md`

Regeneration: `python3 tools/pcb/gen_v3_sch.py` for the schematic. The
production fab exporter (`python3 tools/pcb/export_v3_fab.py`) requires a
candidate board with zero physical DRC violations and zero schematic/PCB
parity warnings; `tools/pcb/audit_v3_parity.py` regression-gates both.

Required before production release (engineering prototype status does not waive these):

- human peer review of schematic and routed board (autoroute is a draft)
- RF keepout verification, controlled-impedance and length rules for USB/SDMMC/camera
- RTC clock-source decision (RX8900CE FOUT vs LSE crystal) and remaining `PIN-MAP.csv` notes
- Gerber/drill sign-off (parity warnings are resolved and regression-gated)
- first-article powered bring-up and test evidence

No sale artifact is released; the manifest keeps sale markets empty and marks
the design pre-release-blocked.

Vendor quote bundles (JLCPCB/PCBWay BOM+CPL formats plus the
Gerber zip) are generated under `../quote-pack/` — see its README for
exact upload steps, board specs, and the honest sourcing gaps.
