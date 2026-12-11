# EcoCell Ocean — Unit Traveler


> **Ocean R0 disposition:** rejected for production and superseded by v3.
> This document is retained for historical/reference use only. It is not
> authorization to fabricate, assemble, charge, deploy, or sell Ocean R0.

One traveler per serialized unit travels with the hardware through
assembly, test, and deployment. Nothing ships without it.

## Identity

| Field | Value |
|---|---|
| Unit serial | `ECO-____-____` |
| Board rev / PCB date code | |
| BOM revision | |
| Firmware image SHA-256 | |
| Radio variant (433 / 868 / 915 MHz) | |
| Enclosure revision | |
| Deployment role flags | |

## Build record

| Date | Station | Operator | Operation | Notes |
|---|---|---|---|---|
| | fab | | bare board received, incoming inspection | |
| | SMT | | top-side population | |
| | SMT | | bottom-side population | |
| | assy | | connectors, THT, harness | |
| | flash | | firmware image + provisioning | |
| | seal | | pressure hull + potting | |

## Test results (from TEST-PLAN)

| Test | Result | Date | Operator |
|---|---|---|---|
| Incoming continuity | | | |
| Unpowered impedance | | | |
| Bring-up quiescent | | | |
| GPS/PPS lock | | | |
| I2C bus | | | |
| Light | | | |
| PM (SPS30) | | | |
| Air mic | | | |
| Hydrophone AFE | | | |
| Emit (with consent) | | | |
| Emit refusal (no token) | | | |
| SD spool / ack-delete | | | |
| LoRa uplink | | | |
| Power gating | | | |
| Emission duty audit | | | |

## Calibration values

| Channel | Correction stored | Date |
|---|---|---|
| Battery divider | | |
| Hydrophone gain | | |
| Mic SPL offset | | |
| EZO-pH (probe serial) | | |
| EZO-ORP (probe serial) | | |
| EZO-DO (probe serial) | | |
| Turbidity curve id | | |
| Anemometer constant | | |
| H2S bump-test (indicative) | | |

## Deployment record

| Field | Value |
|---|---|
| Site | |
| Coordinates | |
| Guardian of record | |
| Consent token id (if emit enabled) | |
| Date deployed / recovered | |
| Condition on recovery | |
| SPE cassette manifest hash | |
