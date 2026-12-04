# Radio integration evidence

## Certified-module assumptions

ESP32-S3-WROOM-1-N8R2 and RAK3172-TE are integrated only under their grant conditions. The finished host still requires product-level review for unintentional emissions, RF exposure, co-location, labeling, antenna pairing, and user instructions.

**Economic respin (v3-E):** U_S3 is now bare ESP32-S3FH4R2 and U_LORA is
RAK3172-T-9-SM-NI. The FH4R2 has no module grant — boards from this
respins are engineering/pilot units only until the host radio section is
separately certified (chip-level certification does not transfer).
RAK3172-T-9-SM-NI shares the RAK3172-T module grant family but the -NI
RF-pad variant and its antenna pairing still need grant review.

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
- no sale unit may use an antenna not paired to the relevant module evidence
- no sale unit may enable a market/band not green in `MARKET-MATRIX.csv`
- no arbitrary fixed-channel narrowband US P2P mode may be enabled under the default DTS profile
