# EcoCell v3.2 manufacturing test and provisioning procedure

**Status: engineering test plan, not an executable or validated factory
procedure.** Numeric acceptance limits, calibrated fixture definitions, a
signed firmware/provisioning workflow, and first-article records are still
missing. Do not use this document alone to accept production inventory.

## 1. Acceptance of bare PCBA

Before firmware, inspect and record: PCBA lot, serial, photos of both sides, connector orientation, USB-C shell seating, SD socket seating, RF connector torque/solder, camera FPC actuator, solder joints under U_S3/U5/U11, and absence of solder balls around fine-pitch parts.

Reject/rework any unit with incorrect battery polarity, damaged seals/connectors, visible shorts, missing BOM parts, or substituted extended parts not recorded in the traveler.

## 2. Safe power-on

Use a current-limited bench supply first. Do not connect a battery until input-path checks pass.

1. Measure resistance to GND on VIN_RAW, VBAT_RAW, VSYS_OR, SYS_3V3, SENSOR_3V3, LORA_3V3, CAM_3V3. Investigate any rail below a documented lot-specific threshold.
2. Apply 5.0 V through USB or solar input at 100 mA limit. Verify input current and SYS_3V3 approximately 3.3 V.
3. Raise current limit. Verify charger input, OR output, buck-boost operation, and INA180 output scaling.
4. Verify load-switch default state is off, then enable SENSOR/LORA/CAM domains and measure each rail. Confirm the shared RTC/environment I2C bus is not accessed until `SENSOR_3V3` and its pull-ups are valid.
5. Verify charge-status and power-good logic levels, including no-input/battery-only behavior.

## 3. Firmware provisioning

1. Flash STM32U5 through TP1 SWD. Record firmware hash, build ID, serial, MAC/UID.
2. Flash ESP32-S3 through TP3 UART0/USB as applicable. Record firmware hash and efuse/secure-boot state.
3. Provision per-unit credentials into protected storage. Never store production secrets in firmware images or the repository.
4. Lock/debug according to the production security policy after test access is no longer needed.

## 4. Functional acceptance test

Each serialized unit must pass:

- U5/S3 boot and interprocessor UART exchange, proving GPIO41 is S3 RX and GPIO42 is S3 TX against the straight copper
- U5/GNSS byte exchange at the ATGM332D-6N-74 default 115200 baud, proving the LPUART pin-swap configuration
- U5/RAK UART2 AT exchange, proving the USART1 pin-swap configuration; S3/RAK UART1 crossing must be separately exercised if that bearer is enabled
- RTC set/read and interrupt or FOUT behavior
- I2C scan and valid readings from SHT40, HP203B, BH1730
- microSD detect/mount/write/read/verify
- GNSS UART data, checksum-valid NMEA/fix transition, and active-antenna current/fault observation
- RAK3172 AT/RF smoke test using approved antenna and regional profile
- camera detect plus frame capture through controlled lighting
- PIR input stimulus test
- air-mic PDM data integrity test
- hydrophone/ultrasonic externally-conditioned-input loopback or reference-head test
- input-current telemetry sanity check against a bench meter
- charge/discharge/protection behavior using a battery simulator or approved pack
- radio coexistence smoke test with final antennas fitted

## 5. Calibration and records

Record reference instrument IDs and uncertainties. Store calibration constants and test evidence in the serialized traveler. A failed unit is quarantined; rework requires a disposition record and retest of every affected gate.

## 6. First-article additional measurements

The first articles additionally require oscilloscope review of regulator ripple/startup, USB eye/overshoot sanity, SD signal integrity, camera clock/data edges, charge thermal behavior, sleep current, RF conducted/radiated behavior, and antenna matching. These measurements are prerequisites for pilot-volume release.
