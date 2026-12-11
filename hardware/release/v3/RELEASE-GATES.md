# EcoCell v3 release gates

A gate may not be marked complete by intent, simulation, or a supplier claim alone. Every gate requires reproducible evidence in the release record.

Ocean R0 is rejected/superseded and must not be used as evidence for these gates. The design-continuity mapping is in `OCEAN-SUCCESSION.md`; all v3 approvals require v3-specific evidence.

## Engineering gates

- [ ] v3 schematic/PCB complete and peer-reviewed
- [x] controlled BOM/CPL generated from the same source revision
- [ ] first-article boards powered, bring-up logged, and faults dispositioned
- [ ] U5 firmware image reproducibly built and flashed
- [ ] S3 firmware image reproducibly built and flashed
- [ ] RAK3172-T RUI3 firmware confirmed and regional bearer validated
- [ ] all lanes produce v3-schema frames with required metadata
- [ ] battery/power transition tests pass
- [ ] mechanical kit passes assembly, sealing, gland, strain-relief, and service checks
- [ ] acoustic vent, board microphone hole, foam-ring path, and microphone frequency response validated
- [ ] land enclosure modified-assembly ingress, UV, corrosion, and service-cycle evidence complete
- [ ] submersible enclosure hydrostatic proof, hypersaline corrosion/fouling plan, and penetration validation complete
- [ ] submerged deployment architecture validated as logger, surface buoy, or cabled surface relay with RF/GNSS limits documented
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
- KiCad 10.0.8 self-review closed the previously documented DRC warning set:
  USB-C silkscreen is inside the board boundary, PDM_CLK/PDM_DATA joins are
  continuous, and track stubs were trimmed without breaking the SENSOR_3V3
  or CC2_RD routes. See `electrical/ECO-V3-ROUTE-CLEANUP.md`; the audit now
  requires zero physical DRC warnings as well as zero errors.
- The package check validates the 49-line controlled/JLC BOM and 115-placement
  JLC CPL. `make test`, U5 target build, S3 ESP-IDF target build, UART
  direction regression checks, and `git diff --check` pass; neither target
  has first-article flash/HIL evidence.
- Full schematic/PCB parity is clean: 0 warnings. Every reserved
  no-connect pin is now documented in the schematic and uses KiCad-native
  unconnected net naming on the board; `tools/pcb/audit_v3_parity.py` fails
  on any regression. Datasheet and independent-review sign-off of the
  reserved pins remains open; see `electrical/drc-parity-report-all.txt`.
- The STEP export log records 14 components without 3D models; mechanical
  fit remains unchecked despite the user-local KiCad model library.
- Board mounting holes H1-H4 are now explicit 2.7 mm NPTH features and the
  land plate/water sled use that trapezoidal pattern. The mechanical checker
  verifies the PCB coordinates, STL hashes, and order-package hashes.
  Hammond insert fit, H2's 1.34 mm copper-edge clearance, all enclosure
  interfaces, sealing and pressure proof still require independent/physical
  evidence.
- The v3.2 water engineering baseline is a retrieved logger, with no
  underwater RF/GNSS or live-telemetry claim and no unqualified communication
  penetration. This resolves scope only; pressure, corrosion, retrieval, and
  wet-head validation remain open.
- `ENGINEERING-ORDER-PACKAGE.md` records a five-PCBA first-article sequence
  plus a complete experimental kit path. All kit selections are frozen in
  `mechanical/COMPLETE-KIT-SELECTIONS.md` as risk-accepted experimental
  engineering specs with validation-on-arrival requirements. This does not
  check any gate: every engineering, compliance, and commercial gate above
  still requires physical evidence produced after parts arrive.
- U5/S3 now compile a local ENV/PWR telemetry path with range-checked,
  validity-tagged records and host codec tests. Local UART wire v2 CRC covers
  frame kind and length as well as payload. U5 appends records to a
  preformatted FAT32 log before forwarding; S3 validates but does not persist
  or uplink. It uses uptime rather than UTC and lacks capacity/ack handling;
  this does not close the schema, storage, lane, or first-article gates.
- These automated checks do not substitute for the remaining unchecked
  engineering, compliance, and commercial gates above.

## Release enforcement

The checked-in manifest intentionally has `sale_allowed: false` and an empty
`sale_markets` list. `tools/compliance/fulfillment_preflight.py` is a
read-only, fail-closed check for a proposed destination: it requires every
gate above to be checked, the market row to be `sale-enabled`, complete
market evidence, and a manifest-approved radio profile. It does not place
orders, enable firmware, or replace legal/compliance review. Run it before
any offer, payment, inventory reservation, or shipment:

```sh
python3 tools/compliance/fulfillment_preflight.py --country US
```

It currently exits blocked by design. Do not change the manifest or gate
checkboxes to make the command pass without the corresponding evidence.
