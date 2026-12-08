# EcoCell v3.2 production-hardening design record

This document is the controlled design-intent record for the v3.2 candidate. It supersedes draft-era assumptions in older design notes and `BOM-DRAFT.csv`; the routed board and fab artifacts remain gated on final DRC and first-article validation.

## Scope status

The v3.2 design is intended for reproducible first-article manufacture and controlled pilot production after validation. It is not yet a certified production product: regulatory/RF validation, first-article bring-up, and manufacturing-test evidence remain required release gates.

## Power architecture

- Input: USB-C or 5 V solar through `J1`/`J2` into the protected `VIN_RAW` input path.
- `F1` is a 750 mA resettable input fuse; `D1` is an SMAJ5.0A transient clamp.
- CN3165 (`U10`) charges the single-cell pack through the independent XB8089AF protection path. `TEMP` is connected to the pack NTC; `ISET` is 2 kΩ.
- `U_OR1` and `U_OR2` are LM66100 ideal-diode OR devices. Input-source priority is inherent in input voltage, and each CE pin is cross-coupled to the opposite input as required by the LM66100 truth table. There is no firmware-controlled battery cutoff in v3.2.
- TPS63802 (`U11`) generates `SYS_3V3`. Feedback is R12=560 kΩ high-side and R13=100 kΩ low-side for 3.30 V nominal. `MODE` is strapped for power-save operation.
- Routing classes are controlled in the KiCad project: 0.40 mm target for the main battery/input/system rails, 0.20 mm target for switched auxiliary rails, and 0.12 mm for signals, all at 0.10 mm clearance. The copper-to-edge minimum is 0.30 mm; see `PCB-CONSTRAINTS.md`.
- INA180A4 (`U13`) measures input current across R14=20 mΩ. `CHG_STAT` (U5 PA7) and `PWR_PG` (U5 PB1) are wired to the U5 through external 100 kΩ pull-ups.
- Sensor/LoRa/camera domains use TPS22918DBVR active-high load switches (`U_LSW1..3`). Their control polarity is active-high and compatible with ordinary GPIO firmware. ON pins have 100 kΩ pull-downs so all three domains default off. The environmental sensors and RTC are powered by always-on `SYS_3V3`; their shared I2C pull-ups are on `SENSOR_3V3`, so firmware enables the sensor domain before initializing or using the I2C bus, including RTC access. The switched sensor rail also powers the external head, microphone, and associated analog front end.
- Camera rails are generated only inside the switched camera domain: XC6206P282MR (`U6`, CAM_2V8) and XC6206P122MR-G (`U7`, CAM_1V2), each with 1 µF input/output capacitors.

## USB-C and ESD

- `J1` is GCT USB4105-GF-A-120. CC1/CC2 each use 5.1 kΩ Rd. Shell is grounded; SBU pins are not used.
- USBLC6-2SC6 (`U8`) is placed at the USB connector. The connector-side data nets are `USB_DP_CONN`/`USB_DM_CONN`; the protected side is `USB_DP_ESD`/`USB_DM_ESD`; R25/R26 are 33 Ω series resistors before ESP32-S3 GPIO20/GPIO19. USBLC6 pin 5 is bypassed to GND with C41=100 nF.
- The USB connector shell overhangs the board edge by design for cable access. The controlled project copper-to-edge minimum is 0.30 mm, matching the intended fab capability; the shell pads are approximately 0.345 mm from the outline. All other copper must meet or exceed the same 0.30 mm floor.

## Storage and external interfaces

- `J4` is a Molex 104031-0811 microSD socket. CMD and DAT0-DAT3 use five independent 47 kΩ pull-ups; R32 is a 47 kΩ pull-up on active-low `SD_CD`.
- PIR, hydrophone/analog, and C4D/CTD heads use locking JST GH connectors (3/4/6 positions). Battery/solar use JST PH SMT connectors.
- Camera uses a bottom-contact Amphenol F32R-1A7H1-11024 24-pin FPC connector matching the common OV2640/ESP32-CAM flex pinout. SCCB SDA/SCL have 4.7 kΩ pull-ups to `CAM_3V3` (R36/R37). RESET is held high in the camera domain and PWDN is grounded; power-domain switching is the hardware reset mechanism.
- RF connectors are Hirose U.FL-R-SMT-1(10). Antenna matching and RF performance are unvalidated until first-article measurement.

## Analog front end — important limitation

The TLV9062 channels are wired as unity-gain buffers for externally conditioned hydrophone/ultrasonic head outputs. Connector pins `HYDRO_RAW`/`ULTRA_RAW` feed the non-inverting inputs; each output is tied back to its inverting input and routed to `HYDRO_AIN`/`ULTRA_AIN`.

This is **not** a charge amplifier, low-noise piezo preamplifier, biased hydrophone front end, or ultrasonic gain stage. Raw passive piezo/hydrophone elements are not a supported production input without an external conditioned head or a future analog redesign. The C4D input remains a digital/UART-oriented head interface plus raw analog provisions; final C4D head electronics are outside this PCB.

## RTC and sensor interrupts

- RX8900CE pinout was corrected/verified: FOE/VDD/VBAT are supplied, FOUT is available to U5, I2C is on the shared bus, and `/INT` is `RTC_INT` with 100 kΩ pull-up (R35).
- BH1730 `/INT` is open-drain and connects to U5 PB10 as `LIGHT_INT` with 100 kΩ pull-up (R34) to `SYS_3V3`. Do not rely on it as an input-only CMOS signal.

## Debug and production-test access

- `TP1` provides U5 3V3/GND/SWDIO/SWCLK/NRST/UART_TX; `TP4` provides U5 UART_RX.
- `TP3` provides S3 UART0 TX/RX plus boot/control pins.
- `TP2` exposes input/battery/rail measurement points.
- Fiducials FID1-FID3 are present. Tooling holes H1-H4 are non-plated mechanical holes.

## Known remaining design risks before volume production

1. RF performance/certification is unvalidated, especially the bare ESP32-S3 2.4 GHz path and antenna matching.
2. The raw analog transducer front end is intentionally minimal and must be treated as externally conditioned-signal-only.
3. No independent human schematic/layout review has yet been recorded.
4. No first article has been powered or measured.
5. The environmental sensor row was centralized away from the dense MCU/SD edge for routing and reduced thermal coupling; confirm enclosure light/proximity requirements before mechanical release.
6. Silkscreen reference cleanup is cosmetic/DFM polish, not electrical correctness.
7. Power-budget currents are preliminary estimates, not measurements or validated operating limits. Verify load-step, thermal, and battery-protection behavior on first articles.
8. USB, SDMMC, camera, and RF controlled-impedance/length targets have not been measured or closed by stackup-aware routing.
