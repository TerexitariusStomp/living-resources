# EcoCell v3 quality plan

Every shipped unit must have a serialized traveler containing:

- PCBA lot, firmware hashes, serial number, MACs, and manifest ID
- visual inspection result
- rail/rail-sequence measurement
- RTC accuracy and GNSS fix result
- acoustic capture and timestamp test
- camera/PIR test
- battery charge/discharge/protection test
- RAK/Wi-Fi/BLE radio test and regulatory profile lock check
- enclosure leak/seal check where applicable
- operator sign-offs and failure/rework log

Calibration records must name reference devices, uncertainty, date, and stored calibration constants. A failed unit is quarantined and cannot be repaired into sale stock without a disposition record.
