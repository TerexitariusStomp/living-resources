# Radio integration evidence

## Current candidate

The current v3.2 engineering board uses a **bare ESP32-S3FH4R2** and
**RAK3172-T-9-SM-NI**. It is not the previously discussed
ESP32-S3-WROOM/RAK3172-TE module configuration. Earlier module grants,
antenna selections, market profiles, and quote evidence do not transfer to
this hardware revision.

The US `us-dts-500k-sf8-rak3172tni-eng-v1` profile documents an engineering
radio configuration only and has `allowed: false`. The approved sale profile
is intentionally unset in the release manifest. The bare S3 RF path requires
host-level authorization/testing; the RAK -NI RF-pad implementation and
antenna pairing require written grant-scope review. No radio transmission
or sale SKU is approved by this document.

## Required records

- module FCC/ISED/CE IDs and grant copies
- approved antenna IDs and gains
- antenna/pigtail photographs and dimensions
- conducted power and frequency checks
- firmware profile name and lock mechanism
- Wi-Fi country lock evidence
- co-location/transmission scheduling analysis
- host EMC pre-scan report
- label/user manual statements

## Hard blockers

- no sale unit may use bare ESP32-S3FH4R2 until separately certified
- no sale unit may use RAK3172-T-9-SM-NI until its grant conditions and
  antenna pairing are explicitly confirmed
- no sale unit may use an antenna not paired to the relevant module evidence
- no sale unit may enable a market/band not green in `MARKET-MATRIX.csv`
- no arbitrary fixed-channel narrowband US P2P mode may be enabled under the default DTS profile
