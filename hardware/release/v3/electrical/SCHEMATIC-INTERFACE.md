# v3 schematic capture requirements

This file records the schematic boundary that must be captured before PCB layout. It is not a substitute for a reviewed schematic.

## Sheets

1. power input/protection/OR/charger/battery protection
2. TPS63802 system rail and load switches
3. STM32U575 core, clock, boot, debug, memory, analog
4. ESP32-S3FH4R2 core, boot/debug, camera, USB, UART links
5. RAK3172-T UART/RF/antenna population options
6. environmental/I2C sensors, GNSS, RTC
7. SPH0641LU4H-1 PDM microphone, external ultrasonic/analog front end,
   C4D/CTD connectors
8. microSD, connectors, ESD, test points, labels/fiducials

## Mandatory ERC/design checks

- CN3165 TEMP pin uses pack NTC; no silent disable
- XB8089AF protects the cell independently of firmware
- U5 graceful shutdown controls LM66100 CE or validated cutoff
- no battery charge path for primary/unknown batteries
- no backfeed to USB VBUS or solar input
- U5 and S3 UART roles, voltage, boot straps, and reset direction documented
- all RF antenna pairings named by certification ID
- all external connectors have ESD/strain/ingress strategy
