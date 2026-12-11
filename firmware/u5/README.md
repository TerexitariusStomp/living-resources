# EcoCell v3 STM32U5 firmware

Sale baseline: **STM32CubeU5 HAL/LL**, not MicroPython and not Zephyr until ADF/MDF support is proven on target.

Production responsibilities:

- low-power scheduler and RTC/GNSS-disciplined timestamps
- SPH0641LU4H-1 PDM capture through U5 MDF, with acoustic response and sample-rate limits validated on hardware
- external ultrasonic/analog capture lane
- SDMMC + exFAT/FAT32 scientific spool with checkpoint/restart integrity
- I²C environmental sensors: SHT40, HP203B, BH1730FVC
- SPI GNSS/RTC/status integration
- UART/IPI handshake to ESP32-S3 transport
- power rail control and graceful low-battery shutdown ahead of XB8089AF cutoff
- calibration identity, frame metadata, and provisioned policy enforcement

Builds today:

    export PATH="$HOME/.local/opt/arm-gnu-toolchain-14.2.rel1-x86_64-arm-none-eabi/bin:$PATH"
    make            # -> build/ecocell-u5.elf/.bin/.hex (arm-none-eabi, STM32U575xx, HAL)

Toolchain deps: GNU Arm toolchain at `~/.local/opt/arm-gnu-toolchain-*` and
STM32CubeU5 at `~/.local/opt/STM32CubeU5` (override `ARM_PREFIX`/`STM32CUBE_U5`).

`src/main.c` compiles two ways: target build (HAL_Init, power-rail GPIO,
60-second environmental/power sample cycle) and host syntax check
(freestanding control contract).
`platform/` carries the HAL module conf and the U575ZG (1 MB) link layout.
Drivers present (compile-verified only; hardware behavior and timing are not validated):
`power_sense` (ADC1 VBAT/IBUS), `rak_uart` (RUI3 AT on USART1),
`gnss_lpuart` (NMEA + GGA on LPUART1), `env_i2c` (SHT40/HP203B/BH1730),
`s3_link` (framed USART2 + CRC16), `dbg_uart` (USART3 console),
`pdm_adf` (ADF1 PDM mic), `sd_spool` (SDMMC1 + FatFs append log).

The current target loop reads power state and the SHT40/HP203B/BH1730 sensors,
encodes validity-tagged binary telemetry, appends each record to
`ECV3LOG.BIN` on a preformatted FAT volume, syncs it, then attempts forwarding
over the local UART-v2 frame whose CRC covers kind, length, and payload.
Sensor-rail power is duty-cycled;
camera and RAK rails remain off. `v3_telemetry.c` defines the records;
`v3_spool.c` defines the on-card framing.

Firmware never formats or repairs a card; use a FAT32 card and inspect copied
logs with `python3 tools/firmware/decode_v3_spool.py ECV3LOG.BIN`. The log is
append-only and is not deleted after forwarding. A write failure suppresses
forwarding and pauses sensing; capacity management, record acknowledgements,
and on-target power-loss recovery still need qualification.

This is not yet an autonomous field product: there is no camera pipeline,
validated RAK session, consent/provisioning path, uplink, sleep-state power
management, or hardware-in-loop qualification.

## Phase-2 modules added (host-tested logic, compile-verified target objects)

The RTC time-discipline path is now integrated: the runtime reads the
RX8900CE each cycle and emits epoch-stamped HEALTH records (clock_source
rtc/uptime) hourly into the SD log and UART stream. Remaining cores compile
and link into the target build but are not yet called by the runtime loop —
the linker strips unreferenced ones. They are the verified cores the
remaining runtime integration will drive:

- `v3_telemetry2` (common): wire-v3 records — GNSS, HEALTH, TRIG, DEPLOY,
  TIME_SYNC — with epoch discipline fields and clock-source quality. Host
  tested including corrupt-input rejection.
- `v3_chunk` (common): chunked large-object transfer with ordered
  reassembly, mid-object join rejection, and bounds checks. Host tested.
- `rtc_rx8900`: RX8900CE BCD/epoch conversion and register codec, fully
  host-tested including leap-year and round-trip cases; I2C transactions
  are compile-verified glue pending first-article validation.
- `pps_core`: 1PPS drift-estimation and tick→epoch arithmetic for the
  PA0 input-capture time discipline. Host tested.
- `guano`: GUANO 1.0 embedded WAV metadata writer implementing the
  production spec (timestamp+precision, position, temperature, gain,
  node/firmware/deployment identity, clock source). Host tested.
- `audio_policy`: science-aligned recording schedule — UK/NERC default of
  1 minute every 5 minutes full-24h, configurable continuous mode, dawn/
  dusk bio-window density, acoustic-activity triggering. Host tested.
- `sched_core`: next-wake computation for the power scheduler. Host tested.
- `wav`: canonical PCM WAV header encode/finalize/validate plus the GUANO
  `guan` RIFF sub-chunk writer — appended at file end per the spec so
  recording streams without buffering. Host tested.
- `audio_spool`: FatFs WAV file lifecycle — `/audio/YYYYMMDD/HHMMSS.wav`
  layout, streaming writes, close-time finalization of sizes plus metadata
  chunk. Compile-verified target glue; power-fail behavior needs
  first-article qualification.

Still missing for the complete product runtime: integration of the
remaining cores (GNSS discipline, audio capture pipeline wiring,
scheduler), ADF DMA double-buffered capture feeding audio_spool, WAV file writing with
power-fail-safe finalization, the real clock tree and STOP2 sleep, SD
capacity management, the camera handshake/path on the S3, RAK LoRaWAN/P2P
sessions, Wi-Fi edge upload, and provisioning. License posture for all
adopted components is inventoried in `firmware/ADOPTED-OSS.md` and enforced
by `tools/firmware/check_licenses.py` in `make test`.

FatFs R0.15 patch2 is vendored from ESP-IDF 5.4.1 under its upstream
redistribution terms; see `third_party/fatfs/README.md`. The local config
disables formatting and exFAT.
