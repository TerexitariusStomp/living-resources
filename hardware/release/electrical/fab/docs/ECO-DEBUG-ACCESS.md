<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# ECO — ESP32-S3 programming-access test pads

**Status: ROUTED / SUPERSEDED — reference service-access correction
implemented; no production fixture is validated and Ocean R0 production
remains rejected.**

This ECO removes the need to touch the ESP32-S3 module casting/land pattern
directly during bench programming. It does not create a production
programming connector, prove a fixture, or make Ocean R0 production-worthy.

## Original defect

`J_DEBUG` exposed UART0 TX/RX, ground, and the board 3.3 V reference, but it
did not expose the boot strap or reset/enable signal. Programming required a
probe directly on module pad 27 (`IO0`/`GPIO0`) and module pad 3 (`EN`).
Pad 27 was not assigned to a board net. That was not a defensible service
or production-test interface.

## Implemented change

The reproducible tool is `tools/pcb/eco_debug_access.py`. It operates on the
authoritative PCB and adds bare copper test pads that are excluded from the
BOM and component-placement file:

- `TP_EN` — 1.0 × 1.0 mm SMD test pad at approximately (21.50, 23.00) mm,
  connected to `EN` / module pad 3.
- `TP_BOOT` — 1.0 × 1.0 mm SMD test pad at approximately (44.50, 36.25) mm,
  connected to `IO0` / module pad 27 / GPIO0.
- Module pad 27 is now assigned to the `IO0` net instead of being netless.

Routing is DRC-clean in the current board. `TP_BOOT` uses a short outer-layer
route without vias. The congested `EN` escape uses a short outer-layer plus
bottom-layer path with two through vias; this is acceptable for the low-speed
reset/enable service signal but is not presented as ideal production layout.

## Service-use constraints

1. Treat both test points as 3.3 V logic signals. Never apply 5 V.
2. Pull `TP_BOOT` low only while resetting through `TP_EN`; release it after
   reset so the ROM/application boot mode is not held in download mode.
3. Do not connect an external driver that fights the existing enable/pull-up
   network. Use a controlled open-drain/open-collector fixture or validated
   low-impedance sequence only after reviewing the schematic netlist.
4. The test pads are small bare-copper features intended for a precision
   service fixture. They are not a user connector and are not strain-relieved.
5. A production fixture requires mechanical drawings, pogo-pin selection,
   alignment/short detection, ESD review, fixture firmware, cycle-life
   validation, and CM acceptance. None of that exists for R0.

## Machine-checkable regression coverage

`tools/pcb/check_ocean_schematic.py` now fails unless all of the following
are present and copper-connected as required:

- `U_MCU.3` and `TP_EN.1` are on `EN` with copper continuity
- `U_MCU.27` and `TP_BOOT.1` are on `IO0` with copper continuity

This is connectivity evidence only, not fixture validation or production
test approval.
