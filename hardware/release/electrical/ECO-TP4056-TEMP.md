<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# ECO — TP4056 pack-temperature input and reduced charge current

**Status: ROUTED / SUPERSEDED — reference safety correction implemented;
Ocean R0 production remains rejected.**

This ECO corrects the worst charger architecture defect in the historical R0
board. It does not make Ocean R0 production-worthy and it does not replace
first-article measurement, pack qualification, independent review, or the v3
design.

## Original defect

- `J_BAT` was a two-pin power-only connector.
- `R_NTC` was a fixed 10 kΩ pull-down. No battery thermistor reached the
  TP4056 `TEMP` input, so pack temperature was not measured.
- `R_PROG` was 1.2 kΩ, targeting about 0.92 A nominal charge current without
  a validated thermal path or pack-current requirement.

## Implemented change

The reproducible tool is `tools/pcb/eco_tp4056_temp.py`. It is idempotent and
operates on the authoritative PCB.

- `J_BAT` is now a 3-pin JST XH connector, shifted 1 mm toward `J_PWR` so its
  larger courtyard clears `J_EMIT`:
  - pin 1 — `VBAT`
  - pin 2 — `GND` (solid plane connection for the battery return)
  - pin 3 — `NTC` pack-thermistor input
- Added `R_NTCU` = 4.75 kΩ from charger `VIN` to `NTC`.
- Changed `R_NTC` from 10 kΩ to 44.2 kΩ from `NTC` to `GND`.
- Changed `R_PROG` from 1.2 kΩ to 5.6 kΩ, reducing nominal charge current to
  approximately `1100 / 5600 = 0.196 A`.
- Routed the new copper on outer layers. Current verification: configured PCB
  DRC reports zero violations and zero unconnected items; schematic/PCB
  parity reports 122 components and 385 connected pads.

## Intended external thermistor

The controlled BOM names Vishay BCcomponents `NTCLE100E3103JB0` as the
reference candidate: 10 kΩ ±5%, B25/85 = 3977 K. It must be thermally
coupled to the cell/pack and wired between `J_BAT.3` and `J_BAT.2` (GND).
A pack-integrated equivalent may be substituted only after resistance,
beta value, tolerance, thermal coupling, and harness evidence are reviewed.

## Nominal TEMP behavior

TP4056 charging is inhibited when `TEMP` is below 45% of `VCC` or above 80%
of `VCC`. With `R_NTCU=4.75 kΩ`, `R_NTC=44.2 kΩ`, and the 10 kΩ/B3977 pack
NTC in parallel with `R_NTC`:

| Condition | Effective lower resistance | TEMP/VCC nominal |
|---|---:|---:|
| 0 °C | 19.19 kΩ | 0.802 |
| 25 °C | 8.155 kΩ | 0.632 |
| 45 °C | 3.938 kΩ | 0.453 |

Nominal threshold crossings are approximately **0.32 °C** at the high-TEMP
(cold) threshold and **45.4 °C** at the low-TEMP (hot) threshold. If the
external NTC is absent, only the 44.2 kΩ pull-down remains and TEMP rises to
about 90% of VCC, inhibiting charge. If the NTC shorts, TEMP falls below the
low threshold, also inhibiting charge.

These are nominal calculations only. Resistor tolerance, NTC tolerance/beta
spread, TP4056 threshold spread, harness resistance, noise, and thermal lag
are not closed by this ECO.

## Required validation before any experimental charging

1. With no pack NTC connected, confirm the charger remains inhibited.
2. With a 10 kΩ resistor substituted for the NTC at room temperature,
   confirm the TEMP pin is approximately 0.63 × VCC and charge enable is
   consistent with the datasheet.
3. Use a resistance decade or calibrated thermistor bath to verify inhibit
   behavior near both thresholds. Record actual values; do not rely on the
   nominal crossings above.
4. Measure charger/package temperature at the actual input voltage, battery
   voltage, charge current, enclosure state, and ambient maximum.
5. Confirm pack protection, pack capacity/charge-rate acceptance, harness
   resistance, strain relief, and cell thermal coupling.
6. Obtain independent electrical review before applying charge voltage to a
   battery. Until then, keep `J_PWR` disconnected.

## Machine-checkable regression coverage

`tools/pcb/check_ocean_schematic.py` now fails unless all of the following
are present and copper-connected as required:

- `U_CHG.1` on `NTC`
- `J_BAT.3` on `NTC` using the 3-pin XH footprint
- `R_NTCU=4.75k` between `VIN` and `NTC`
- `R_NTC=44.2k` on the `NTC` node
- `R_PROG=5.6k`
- copper continuity from `U_CHG.1` to `J_BAT.3`, `R_NTCU.2`, and `R_NTC.1`
- copper continuity from `R_NTCU.1` to charger `VIN`

This is connectivity and value evidence only, not charger qualification.
