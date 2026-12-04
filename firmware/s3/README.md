# EcoCell v3 ESP32-S3 firmware

Sale baseline: **ESP32-S3-WROOM-1-N8R2** under native **ESP-IDF**. Bare ESP32-S3FH4R2 is engineering-only and must never be provisioned into a sale SKU.

Production responsibilities:

- secure boot / flash encryption where supported by the final design
- provisioned country/domain locks, serialized identity, and unique credentials
- Wi-Fi station/AP provisioning with regional channel restrictions
- BLE commissioning only during approved provisioning windows
- OV2640 camera capture and consent-gated emit/cloud-write policy checks
- UART/RUI3 bearer control for RAK3172-TE
- LXMF/Reticulum-compatible uplink and queued frame transport
- OTA update with rollback and signed-manifest validation
- manufacturing self-test and serial/manifest logging

Builds today:

    . ~/.local/opt/esp-idf/export.sh   # ESP-IDF v5.4.1, esp32s3 tools
    idf.py build                       # -> build/ecocell-s3.bin (esp32s3, 8 MB flash)

`src/main.c` (`s3_entry`) is wrapped by `main/app_main.c` in a real IDF
component that also compiles the shared `v3_regulatory`/`v3_frame` code.
Drivers present (compile-verified, hardware bring-up pending): `u5_link`
(UART1 frame transport on IO41/42, same wire format as the U5-side
`s3_link`), `nvs_prov` (provisioning record in the `ecocell` namespace),
`wifi_lock` (country-locked STA init per market matrix).

Still needed before production claims: RAK P2P session logic riding the
U5 bearer, camera driver + frame pipeline, LXMF/RNS uplink adapter, OTA
with rollback, manufacturing self-test, and hardware-in-loop tests.
