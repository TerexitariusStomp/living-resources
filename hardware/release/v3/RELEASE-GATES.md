# EcoCell v3 release gates

A gate may not be marked complete by intent, simulation, or a supplier claim alone. Every gate requires reproducible evidence in the release record.

## Engineering gates

- [ ] v3 schematic/PCB complete and peer-reviewed
- [x] controlled BOM/CPL generated from the same source revision
- [ ] first-article boards powered, bring-up logged, and faults dispositioned
- [ ] U5 firmware image reproducibly built and flashed
- [ ] S3 firmware image reproducibly built and flashed
- [ ] RAK3172-T/TE RUI3 firmware confirmed and regional bearer validated
- [ ] all lanes produce v3-schema frames with required metadata
- [ ] battery/power transition tests pass
- [ ] mechanical kit passes assembly, sealing, gland, strain-relief, and service checks
- [ ] field pilot runs for the required duration with recovery/fault logs

## Compliance gates

- [ ] radio integration evidence reviewed
- [ ] host EMC/unintentional-radiator evidence reviewed
- [ ] RF exposure/co-location and antenna pairing reviewed
- [ ] battery UN38.3 and IEC62133-2 evidence obtained
- [ ] labeling and user documentation reviewed
- [ ] SBOM/HBOM, credentials, secure update, vulnerability disclosure, and support period published
- [ ] market matrix row is sale-enabled for destination country
- [ ] export/sanctions/importer/tax checks completed for destination

## Commercial gates

- [ ] landed cost and amortized compliance cost reviewed
- [ ] non-subsidized repeat-manufacturing quote exists
- [ ] support/warranty/RMA process exists
- [ ] installation and quick-start are validated by a non-author user
- [ ] fulfillment blocks non-green market rows

## Repository evidence (not production approval)

- Installed board has 0 physical DRC violations and 0 unconnected pads;
  schematic ERC has 0 errors and 0 warnings.
- The package check validates the 49-line controlled/JLC BOM and 115-placement
  JLC CPL. `make test`, U5 target build, S3 ESP-IDF target build, and
  `git diff --check` pass; neither target has first-article flash/HIL evidence.
- Full schematic/PCB parity is clean: 0 warnings. Every reserved
  no-connect pin is now documented in the schematic and uses KiCad-native
  unconnected net naming on the board; `tools/pcb/audit_v3_parity.py` fails
  on any regression. Datasheet and independent-review sign-off of the
  reserved pins remains open; see `electrical/drc-parity-report-all.txt`.
- The STEP export log records 14 components without 3D models; mechanical
  fit remains unchecked despite the user-local KiCad model library.
- These automated checks do not substitute for the remaining unchecked
  engineering, compliance, and commercial gates above.
