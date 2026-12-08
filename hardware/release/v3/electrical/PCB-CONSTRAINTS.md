# EcoCell v3.2 PCB constraints

Engineering constraints for the v3.2 hardening candidate; not a production
release approval.

- two-layer FR4; JLC 4 mil process floor is 0.10 mm copper clearance/trace, but power nets are wider by class below
- single-sided assembly target
- MainPower nets (`VIN_RAW`, `VIN_5V`, `BAT_VM`, `VBAT_RAW`, `VBAT_SNS`, `VSYS_OR`, `VIN_SENSE`, `SYS_3V3`) use 0.40 mm target tracks, 0.10 mm clearance, and 0.60/0.30 mm vias
- AuxPower nets (`SENSOR_3V3`, `LORA_3V3`, `CAM_3V3`, `CAM_2V8`, `CAM_1V2`) use 0.20 mm target tracks, 0.10 mm clearance, and 0.60/0.30 mm vias
- signal nets use 0.12 mm default tracks and 0.10 mm clearance; any neck-down below 0.10 mm is a DRC blocker
- controlled project copper-to-edge minimum is 0.30 mm; minimum hole-to-hole is 0.25 mm
- bare ESP32-S3 and RAK3172-T-9-SM-NI RF paths need appropriate ground keepout/return geometry and antenna matching; no 50 Ω impedance result or certification is claimed until stackup and RF measurements are reviewed
- U5 MDF/PDM clock and data routed away from switcher/RF aggressors
- SDMMC and camera timing/length/skew remain subject to first-article signal-integrity review; the current two-layer route is not length-matched
- TPS63802 hot loop minimized; charger and switching heat kept away from microphone and pack NTC path
- battery connector, solar connector, and wet-side harnesses mechanically retained and potted/strain-relieved
- programming/debug through pogo pads: U5 SWD/UART, S3 UART0/boot, rail/current points
- fiducials and tooling strips selected to support all shortlisted turnkey vendors
- no soldermask-defined antenna structures and no test coupon-only RF assumptions
