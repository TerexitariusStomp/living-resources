<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Ocean R0 to v3 succession map

Ocean R0 is closed as rejected for production. This document maps its former
production blockers into the v3.2 successor design. It is a design-continuity
record, not production approval.

## Design/documentary items addressed in v3.2

| Ocean R0 blocker | v3.2 successor evidence | Remaining truth |
|---|---|---|
| TP4056 enable/TEMP/battery-safety architecture | CN3165 charger, programmed `ISET`, pack-NTC `TEMP`, independent XB8089AF protection, input fuse/TVS, and ideal-diode ORing are documented in `DESIGN-v3.2-PRODUCTION.md` and present in the controlled design. | Charger behavior, pack thermistor integration, thermal rise, and protection-trip behavior require first-article measurement. |
| MT3608/SRR7045 boost sizing and poor R0 power geometry | R0 boost/LDO split is replaced by a TPS63802 buck-boost system rail with controlled power-routing widths. | Load budget, rail noise, efficiency, startup and thermal margin are not closed until measured. |
| Capacitor derating/effective capacitance | Controlled BOM/CPL are generated from one source revision and the design record identifies rail functions. | DC-bias effective capacitance, ripple, transient response, and minimum rail capacitance still require engineering review/measurement. |
| ICS-43434 microphone EOL | v3 substitution surgery selected assembler-stocked `SPH0641LU4H-1` (`C2879853`), retained the acoustic hole, updated the board/BOM, and verified rotation/package consistency. | Acoustic performance, firmware format/gain, clocking, and production lifecycle remain validation items. |
| Generic CdS LDR and uncontrolled optical sensing | v3 uses a specified BH1730 ambient-light sensor on the controlled I2C design rather than a generic CdS element. | Enclosure optical path and market compliance evidence remain open. |
| Pump flyback exact MPN | v3 does not carry forward the unspecified R0 offboard pump-driver design as production authority. External actuator/head interfaces must be specified per use case. | Any pump/actuator implementation requires its own load, flyback, cable, thermal, and consent-control validation. |
| No production programming access | v3 has routed test-pad arrays: U5 SWD/UART/NRST at TP1/TP4, power rails at TP2, and ESP32-S3 boot/UART access at TP3. | A production fixture, probe mechanicals, flashing instructions, and validated programming cycle remain open. |
| Native USB unavailable | v3 routes the ESP32-S3 native USB through a protected USB-C implementation with CC resistors, ESD device, series resistors, fuse, and TVS. | USB functionality and EMC require first-article/compliance evidence. |
| Generated R0 schematic not design authority | v3 has a maintained design record, generated native schematic, controlled reference map, and parity regression tooling. | Independent human schematic/layout review is still open. |
| R0 geometry/power-layout audit | v3 has a layout-quality audit, controlled constraints, clean error-level DRC, and a bounded accepted-warning set enforced by audit tooling. | RF, rail-noise, EMC, thermal, and mechanical-fit measurements remain open. |
| BOM sourcing/lifecycle evidence | v3 has a 49-line controlled/JLC BOM, 115-placement CPL, substitution surgery, live draft-package BOM matching, and rotation-preview evidence. | Live stock is transient; non-subsidized repeat manufacturing quotes and final supplier sign-off remain open. |

## Gates that cannot be inherited or paper-closed

These remain open in `RELEASE-GATES.md` until real evidence exists:

- independent human schematic/PCB review;
- first-article fabrication, assembly, inspection, power-up, and fault disposition;
- reproducible firmware images flashed and validated on target hardware;
- battery/power transition, charger, protection, thermal, and rail-noise tests;
- radio/RF/EMC/exposure, battery transport/safety, labeling, and market compliance;
- enclosure/mechanical/sealing/service validation;
- field pilot duration and recovery/fault evidence;
- commercial support, warranty/RMA, landed-cost, and destination-market release.

## Rule

Do not use the rejected Ocean R0 package to satisfy v3 evidence. v3 must
close its own gates with v3-specific artifacts, measurements, supplier
records, and signed review evidence.
