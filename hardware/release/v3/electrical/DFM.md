# EcoCell v3 DFM checklist

## Procurement

- quote JLC, PCBWay, NextPCB, and Elecrow with identical controlled inputs
- verify RAK3172-T-9-SM-NI, STM32U575ZGT6, and ESP32-S3FH4R2 (economic respin) 
- verify USB-C 6-pin and microSD connector datasheet/footprint/mechanical rating
- keep unique extended BOM lines ≤35 where possible
- record promotional cost separately from repeatable cost

## Assembly

- module orientation checked against CPL and assembly drawing
- IPEX/MHF variant mechanically distinguished from RF-pad variant
- U5 and S3 pogo pads accessible after enclosure/harness assembly
- no hand-soldered headers required for sale units
- conformal coating mask defined only after enclosure/leak test

## Bring-up order

1. inspect/joint-quality check
2. input protection and unpowered rail resistance
3. battery protection with bench cell simulator
4. input-priority/OR behavior
5. TPS63802 rails and quiescent current
6. U5 boot/SD/RTC/environmental bus
7. S3 boot/provisioning/country lock
8. RAK firmware/profile lock and conducted spot check
9. acoustic/camera/env lanes
10. battery charge/termination and transition tests
