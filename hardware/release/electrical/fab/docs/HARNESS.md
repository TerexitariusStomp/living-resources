<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Harness drawings — ecocell-ocean


> **Ocean R0 disposition:** rejected for production and superseded by v3.
> This document is retained for historical/reference use only. It is not
> authorization to fabricate, assemble, charge, deploy, or sell Ocean R0.

Board-side connector pinouts are checked against the authoritative routed
PCB by `tools/pcb/check_ocean_harness.py`. The PCB-derived KiCad netlist is
the source of pin/net truth. Field-side wiring uses the connector family
shown for each reference; every run leaving the enclosure passes a cable
gland and gets a service loop.

Wire spec unless noted: 26 AWG stranded, tinned ends for headers,
JST XH crimps for board sockets. Signals to the submerged heads run in
shielded twisted pair where marked **STP**.

## Connector pinouts

| Conn | Type | Pin → net (1-based) | Harness note |
|---|---|---|---|
| J_BAT | JST XH-3 | 1 VBAT · 2 GND · 3 NTC | Reference safety ECO: 20 AWG red/black to an approved protected 1-cell Li-ion pack; 30 mm max. Pin 3 connects to a 10k B25/85=3977K pack thermistor whose other end returns to pin 2/GND. Record pack MPN, NTC resistance at a known temperature, and UN38.3 evidence. Absence of the NTC inhibits charging by pulling TEMP high. R0 is still not approved for charging or production. **Secondary-harvest path:** a supplemental source terminates in its own regulator/charge module whose output is approved for the battery rail here via Y-harness — never onto J_PWR's TP4056 input |
| J_PWR | JST XH-2 | 1 VIN · 2 GND | 20 AWG to solar/DC input; fuse 1 A inline |
| J_AUX | JST XH-2 | 1 +5V · 2 PUMP_SW | Pump cartridge output. Install the specified flyback diode at the cartridge only after its rating is selected for the actual pump. |
| J_CAM | 1×5 hdr 2.54 | 1 CAM_3V3 · 2 GND · 3 UART3_RX · 4 UART3_TX · 5 CAM_RST | flat ribbon to camera flex; keep <15 cm, shield if longer |
| J_GPS | 1×5 hdr 2.54 | 1 +3V3 · 2 GND · 3 UART2_RX · 4 UART2_TX · 5 PPS | GPS module on float tether head; PPS is the array timing edge — do not daisy-chain |
| J_LORA | 1×6 hdr 2.54 | 1 +3V3 · 2 GND · 3 UART1_RX · 4 UART1_TX · 5 LORA_M0 · 6 LORA_M1 | E22 module plugs direct or on 10 cm ribbon; M0/M1 are mode selects |
| J_DEBUG | 1×4 hdr 2.54 | 1 +3V3 · 2 GND · 3 DEBUG_TX · 4 DEBUG_RX | USB-UART service dongle; not fitted at sea |
| J_PIR | 1×3 hdr 2.54 | 1 +3V3 · 2 GND · 3 PIR_OUT | PIR behind enclosure dome; 20 cm lead |
| J_CTD | JST XH-4 | 1 CTD_S_P · 2 CTD_S_N · 3 CTD_EXC_P · 4 CTD_EXC_N | **STP** to conductivity cell; excite pair twisted together |
| J_HYDRO | JST XH-2 | 1 HYDRO_SIG · 2 GND | **STP** to potted hydrophone puck, 1–2 m; sleeve the piezo lead |
| J_EMIT | JST XH-2 | 1 EMIT_SIG · 2 GND | to emit transducer via Q_EMIT gate; consent-gated lane |
| J_SPK | 1×2 hdr 2.54 | 1 SPK_P · 2 SPK_N | twisted pair to playback transducer, <50 cm; differential output, neither pin goes to GND |
| J_KILL | 1×2 hdr 2.54 | 1 EN_AMP · 2 GND | amp enable jumper — short to energise playback path |
| J_SD | microSD socket | 2 SD_CS · 3 SPI2_MOSI · 4 +3V3 · 5 SPI2_SCK · 6 GND · 7 SPI2_MISO · SH GND | On-board microSD socket; all four shell tabs are grounded. |

## Float tether (ocean pod link)

Submerged pod to surface float: 4-conductor polyurethane tether,
Kevlar strain member — **not** a data cable; the pod reads locally and
the float carries GPS/antenna/solar. Conductors: +3V3, GND, UART2_RX,
UART2_TX, PPS. Terminate both ends in IP68 glands; pot the pod-side
penetrator per `ENCLOSURE.md` Form C.

## Harness checks (production)

1. Continuity pin-for-pin against this table — a swapped XH pair is a
   dead head, not a software bug.
2. Hipot/insulation check on the tether at 2× working voltage.
3. Log harness serial + wire lengths in `UNIT-TRAVELER.md` for each unit.
