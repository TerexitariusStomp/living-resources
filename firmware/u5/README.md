# EcoCell v3 STM32U5 firmware

Sale baseline: **STM32CubeU5 HAL/LL**, not MicroPython and not Zephyr until ADF/MDF support is proven on target.

Production responsibilities:

- low-power scheduler and RTC/GNSS-disciplined timestamps
- T5837 PDM capture through U5 MDF, 48/96 kHz nominal and validated near-ultrasonic profiles
- external ultrasonic/analog capture lane
- SDMMC + exFAT/FAT32 scientific spool with checkpoint/restart integrity
- I²C environmental sensors: AHT20, HP203B, BH1730FVC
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
sleep loop) and host syntax check (same control contract, freestanding).
`platform/` carries the HAL module conf and the U575ZG (1 MB) link layout.
Drivers present (compile-verified, hardware bring-up pending):
`power_sense` (ADC1 VBAT/IBUS), `rak_uart` (RUI3 AT on USART1),
`gnss_lpuart` (NMEA + GGA on LPUART1), `env_i2c` (AHT20/HP203B/BH1730),
`s3_link` (framed USART2 + CRC16), `dbg_uart` (USART3 console),
`pdm_adf` (ADF1 PDM mic), `sd_spool` (SDMMC1 raw blocks).

Still needed before production claims: DMA/double-buffered mic capture,
checkpointed spool writer, GNSS time discipline, RAK P2P session logic,
hardware-in-loop tests, and the frame builder.
