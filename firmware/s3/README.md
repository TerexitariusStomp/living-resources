# EcoCell v3 ESP32-S3 firmware

Current v3.2 hardware is an **engineering candidate with a bare
ESP32-S3FH4R2** under native **ESP-IDF**. It is not a sale configuration:
the chip-level RF implementation is not a pre-certified module, no
market-approved profile is selected, and the image must not transmit. The
future sale radio architecture is undecided and requires its own board and
compliance review.

Production responsibilities:

- secure boot / flash encryption where supported by the final design
- provisioned country/domain locks, serialized identity, and unique credentials
- Wi-Fi station/AP provisioning with regional channel restrictions
- BLE commissioning only during approved provisioning windows
- OV2640 camera capture and consent-gated emit/cloud-write policy checks
- RAK3172-T bearer coordination with the U5 radio-control path
- LXMF/Reticulum-compatible uplink and queued frame transport
- OTA update with rollback and signed-manifest validation
- manufacturing self-test and serial/manifest logging

Builds today:

    . ~/.local/opt/esp-idf/export.sh   # ESP-IDF v5.4.1, esp32s3 tools
    idf.py build                       # -> build/ecocell-s3.bin (esp32s3, 8 MB flash)

`src/main.c` (`s3_entry`) is wrapped by `main/app_main.c` in a real IDF
component that also compiles the shared `v3_regulatory`/`v3_frame` code.
Drivers present (compile-verified, hardware bring-up pending): `u5_link`
(UART1 wire-v2 transport with IO42 TX / IO41 RX to match the straight U5
copper; CRC covers frame kind, length, and payload), `nvs_prov` (provisioning record in the `ecocell` namespace),
`wifi_lock` (country-locked STA init per market matrix).

The runtime now receives and validates versioned ENV/PWR telemetry from the
U5 over the local UART. It does not persist or uplink those records; the U5
keeps the append-only local SD log. The regulatory state remains blocked even
if NVS contains a profile string.

Still needed before product claims: acknowledged store/forward, market-bound
signed-profile validation, RAK P2P session logic, camera driver and
consent-aware pipeline, LXMF/RNS uplink, signed OTA with rollback,
manufacturing self-test, and hardware-in-loop tests. A successful compile or
UART frame is not a validated sensor measurement or a durable receipt.
