<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Adopted open-source components — firmware license inventory

Controlled inventory per the ≤5% custom rule. Every adopted component is
commercially usable. Verified licenses; no GPL/LGPL copyleft is required by
the current design (copyleft would be acceptable per policy, none needed).

| component | version | license | role |
|---|---|---|---|
| STM32CubeU5 HAL/LL | per `~/.local/opt/STM32CubeU5` | BSD-3-Clause | U5 hardware access (ADF, GPDMA, SDMMC, I2C, UART, power) |
| CMSIS Core/Device | bundled with CubeU5 | Apache-2.0 | register/interrupt model |
| ESP-IDF | 5.4.1 | Apache-2.0 | S3 platform, Wi-Fi, NVS, flash |
| esp32-camera | registry v2.0.15 pin, integrated via main/idf_component.yml | Apache-2.0 | OV2640 SCCB + LCD_CAM capture |
| FatFs | R0.15 patch2 | permissive (BSD-equivalent) | SD filesystem |

## Explicitly excluded

- STM32CubeU5 proprietary middleware: USBPD, TouchSensing, Network library,
  ThreadX wrapper — proprietary ST terms, none needed, do not adopt.
- USB stacks, audio codecs, compression libraries, on-device ML — not needed
  or contrary to project architecture (ML stays edge-side Python).
- LoRaWAN stack: unnecessary — the RAK3172 implements it in-module; the AT
  interface carries no licensing obligation.
- GUANO: format specification only (github.com/riggsd/guano-spec);
  `firmware/u5/src/guano.c` is our own implementation of the documented
  format, no upstream code copied.
- Reticulum/LXMF: future edge-side seam; license review required before
  any adoption. Not part of this firmware program.

## Verification

`python3 tools/firmware/check_licenses.py` runs in `make test` and fails if
this inventory loses an adopted component or an unapproved license appears.

## Bespoke-code ceiling

The <=5%-custom rule cannot be ratio-enforced in-repo: the dominating
adopted stacks (STM32CubeU5 HAL, ESP-IDF, esp32-camera) are external, so
any in-repo ratio is meaningless. The enforced proxy is an absolute cap —
first-party firmware C/H across `firmware/u5/src`, `firmware/s3/src`, and
`firmware/common/c` must stay at or below **6000 lines**, checked by
`tools/firmware/check_licenses.py` in `make test`. The firmware is thin
orchestration over adopted stacks; exceeding the ceiling requires either
adopting OSS for the functionality or amending this file with a written
justification — never silent growth.
