<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell Ocean Bench Bring-Up


> **Ocean R0 disposition:** rejected for production and superseded by v3.
> This document is retained for historical/reference use only. It is not
> authorization to fabricate, assemble, charge, deploy, or sell Ocean R0.

## Programming access

The ESP32-S3-WROOM-1-N16 is programmed through UART0. Native USB is not a
supported programming path on this PCB: GPIO19/20 are assigned to board
signals rather than the USB D-/D+ function.

`J_DEBUG` is a 1x4, 2.54 mm header:

| Pin | PCB net | Connection |
| --- | --- | --- |
| 1 | +3V3 | Board 3.3 V reference/output |
| 2 | GND | Common ground |
| 3 | DEBUG_TX | MCU module pad 37 / GPIO43 / UART0 TX |
| 4 | DEBUG_RX | MCU module pad 36 / GPIO44 / UART0 RX |

The header does not carry the boot or reset straps. The reference PCB now
exposes them on two bare 1.0 × 1.0 mm test pads: `TP_BOOT` (`IO0`/GPIO0) and
`TP_EN` (`EN`). For bench programming, use a 3.3 V TTL USB-UART adapter and a
controlled two-point pogo/jumper fixture on those test pads. Power the logic
from the installed battery or a current-limited battery emulator at `J_BAT`;
`J_PWR` is the charger input, not the logic power connector:

1. Connect the battery or emulator to `J_BAT` (pin 1 `VBAT`, pin 2 `GND`, pin 3 pack `NTC` when a validated thermistor is present).
   Keep `J_PWR` disconnected unless separately testing the charge path.
   Keep the USB-UART adapter's VCC pin disconnected.
2. Connect adapter GND to `J_DEBUG.2`, adapter RX to `J_DEBUG.3`, and
   adapter TX to `J_DEBUG.4`. Use 3.3 V logic; never apply 5 V UART levels.
3. Pull `TP_BOOT` (`IO0` / `GPIO0`) to `J_DEBUG.2` (GND).
4. Momentarily pull `TP_EN` (`EN`) low, then release it while GPIO0 remains
   low. This samples the ROM download strap on reset.
5. Release GPIO0 after reset and query the ROM loader with the installed
   `esptool` version. Flash only with the image's documented partition
   offsets; offsets depend on the firmware image and partition table.
6. Remove the fixture and power-cycle the board to start the application.

`J_DEBUG.1` is a board 3.3 V reference/output, not an adapter power input.
Do not connect two 3.3 V sources together.

This is a bench/service interface, not a production programming connector:
GPIO0 and EN are available on small bare test pads rather than requiring
direct contact with the module pads. A pogo fixture must still be designed,
aligned, checked for shorts, ESD-reviewed, and validated before power is
applied. See `ECO-DEBUG-ACCESS.md`.

## First power-up

1. Inspect assembly polarity, solder bridges, and connector orientation.
   Keep `J_AUX` unloaded and leave `J_PWR` disconnected.
2. Check unpowered resistance per `TEST-PLAN.md`. Connect a current-limited
   battery emulator at `J_BAT` within the selected cell's specified voltage
   range. Start at a low current limit; increase only after confirming no
   fault and recording the observed current.
3. Verify `VBAT`, the boost `+5V` rail, and `+3V3` before adding external
   loads. Stop if any rail is out of its component datasheet range.
4. **HARD STOP: do not test or use onboard charging yet.** Top Power
   TP4056 pin 8 is active-high `CE`; the current ECO revision routes
   `U_CHG.8` to charger `VIN`/`VCC`. A separate reference TEMP ECO adds
   `J_BAT.3`, `R_NTCU=4.75 kΩ`, `R_NTC=44.2 kΩ`, and reduces `R_PROG` to
   5.6 kΩ (about 0.196 A nominal). First independently verify the pin
   mapping, revised pad/net map, copper routes, thermistor integration,
   and measured TEMP thresholds in `ECO-TP4056-TEMP.md`. Do not charge until
   charger copper, regulator, pack protection, and thermal limits are reviewed.
5. Check the MCU EN level and UART0 boot log. Confirm GPIO0 is released for
   normal flash boot.
6. Verify I2C pull-ups and probe the BMP390, BME280, and TCA9535 addresses.
   Confirm the TCA9535 outputs stay in their intended states through reset.
7. Verify I2S clocks/data before connecting the speaker. `J_SPK` is a
   differential amplifier output; connect the speaker across its two
   speaker pins, not from either pin to GND.
8. Test the autosampler output separately with a current-limited load.
   Install the specified SS14 flyback diode across the pump terminals in
   the cartridge before connecting an inductive pump: cathode to `+5V`,
   anode to `PUMP_SW`.

The board's current KiCad DRC and schematic/PCB pad-net parity checks pass.
No physical assembly or electrical bring-up has been performed in this
workspace; the steps above are a test plan, not a claim of hardware
validation.
