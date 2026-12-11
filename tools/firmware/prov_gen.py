#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bench provisioning generator for the EcoCell S3.

Builds the binary NVS provisioning blob exactly matching the C struct
s3_prov_record_t (firmware/s3/src/nvs_prov.h) and emits the CSV input for
esp-idf's nvs_partition_gen, plus the flash commands. Run at the bench
with the operator's own credentials — secrets never enter the repo, the
generated files are gitignored artifacts.

Struct layout (ESP32 is little-endian, natural alignment):
  u32 hardware_rev | char radio_profile_id[64] | char antenna_id[64]
  u8 consent_signed | u8 uplink_ready (+2 pad) | char wifi_ssid[33]
  char wifi_pass[65] | char endpoint_url[160] | u32 magic=0xEC0331
"""
import struct
import sys

MAGIC = 0xEC0331


def pad(s, n):
    b = s.encode("ascii", "strict")
    assert len(b) < n, f"value too long for {n}-byte field"
    return b + bytes(n - len(b))


def build(hw_rev, profile, antenna, consent, uplink, ssid, pw, url):
    blob = struct.pack("<I", hw_rev)
    blob += pad(profile, 64) + pad(antenna, 64)
    blob += bytes([1 if consent else 0, 1 if uplink else 0]) + bytes(2)
    blob += pad(ssid, 33) + pad(pw, 65) + pad(url, 160)
    blob += struct.pack("<I", MAGIC)
    assert len(blob) == 4 + 64 + 64 + 4 + 33 + 65 + 160 + 4, len(blob)
    return blob


if __name__ == "__main__":
    if len(sys.argv) != 9:
        sys.exit(
            "usage: prov_gen.py HW_REV PROFILE ANTENNA CONSENT(0/1) "
            "UPLINK(0/1) SSID PASS URL\n"
            "writes prov_blob.bin + prov.csv; then:\n"
            "  python $IDF_PATH/components/nvs_flash/nvs_partition_generator/"
            "nvs_partition_gen.py generate prov.csv prov_nvs.bin 0x6000\n"
            "  esptool.py write_flash <nvs-offset> prov_nvs.bin")
    blob = build(int(sys.argv[1], 0), sys.argv[2], sys.argv[3],
                 sys.argv[4] == "1", sys.argv[5] == "1",
                 sys.argv[6], sys.argv[7], sys.argv[8])
    with open("prov_blob.bin", "wb") as f:
        f.write(blob)
    with open("prov.csv", "w") as f:
        f.write("key,type,encoding,value\n")
        f.write("ecocell,namespace,,\n")
        f.write(f"prov,data,hex2bin,{blob.hex()}\n")
    print(f"prov_blob.bin: {len(blob)} bytes; prov.csv written")
