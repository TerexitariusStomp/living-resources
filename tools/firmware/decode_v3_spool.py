#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Validate and print JSONL from an EcoCell v3 SD log; no writes to input."""

import argparse
import json
import struct
import sys
from pathlib import Path

FILE_MAGIC = b"ECOCELLG"
RECORD_MAGIC = b"ECV3"
FILE_HEADER_SIZE = 16
RECORD_HEADER_SIZE = 8
MAX_PAYLOAD = 240


def crc16(data):
    crc = 0xFFFF
    for value in data:
        crc ^= value
        for _ in range(8):
            crc = (crc >> 1) ^ (0xA001 if crc & 1 else 0)
    return crc


def valid_file_header(data):
    return (
        len(data) == FILE_HEADER_SIZE
        and data[:8] == FILE_MAGIC
        and data[8] == 1
        and data[9:14] == bytes(5)
        and struct.unpack_from("<H", data, 14)[0] == crc16(data[:14])
    )


def decode_payload(kind, payload):
    if kind == 0x11 and len(payload) == 24:
        (version, reserved, sequence, uptime, valid, temp, rh, pressure,
         baro_temp, lux) = struct.unpack("<BBIIHhHihH", payload)
        if version != 1 or reserved or valid & ~0x1F:
            raise ValueError("invalid ENV flags/version")
        values = {
            "temp_c100": temp if valid & 1 else None,
            "rh_x100": rh if valid & 2 else None,
            "pressure_pa": pressure if valid & 4 else None,
            "baro_temp_c100": baro_temp if valid & 8 else None,
            "lux_x10": lux if valid & 16 else None,
        }
        if ((valid & 1 and not -4000 <= temp <= 12500)
                or ((valid & 1) == 0 and temp)
                or (valid & 2 and rh > 10000)
                or ((valid & 2) == 0 and rh)
                or (valid & 4 and not 20000 <= pressure <= 120000)
                or ((valid & 4) == 0 and pressure)
                or (valid & 8 and not -4000 <= baro_temp <= 8500)
                or ((valid & 8) == 0 and baro_temp)
                or ((valid & 16) == 0 and lux)
                or not valid):
            raise ValueError("ENV value outside accepted range")
        return {"kind": "ENV", "sequence": sequence, "uptime_ms": uptime,
                **values}
    if kind == 0x12 and len(payload) == 18:
        (version, reserved, sequence, uptime, valid, vbat, ibus,
         charge, power_good) = struct.unpack("<BBIIHHhBB", payload)
        if (version != 1 or reserved or not valid or valid & ~0x0F
                or charge > 1 or power_good > 1
                or (valid & 1 and vbat > 5000)
                or ((valid & 1) == 0 and vbat)
                or (valid & 2 and not -30000 <= ibus <= 30000)
                or ((valid & 2) == 0 and ibus)
                or ((valid & 4) == 0 and charge)
                or ((valid & 8) == 0 and power_good)):
            raise ValueError("invalid POWER values/flags")
        return {
            "kind": "POWER", "sequence": sequence, "uptime_ms": uptime,
            "vbat_mv": vbat if valid & 1 else None,
            "ibus_ma": ibus if valid & 2 else None,
            "charge_active": bool(charge) if valid & 4 else None,
            "power_good": bool(power_good) if valid & 8 else None,
        }
    raise ValueError("unknown telemetry kind or payload length")


def decode_bytes(data):
    if len(data) < FILE_HEADER_SIZE or not valid_file_header(data[:16]):
        raise ValueError("invalid EcoCell log header")
    records = []
    warnings = []
    offset = FILE_HEADER_SIZE
    while offset < len(data):
        start = offset
        if len(data) - offset < RECORD_HEADER_SIZE:
            warnings.append(f"truncated tail at byte {offset}")
            break
        if data[offset:offset + 4] != RECORD_MAGIC:
            next_record = data.find(RECORD_MAGIC, offset + 1)
            if next_record < 0:
                warnings.append(f"unparsed tail at byte {offset}")
                break
            warnings.append(f"skipped damaged bytes {offset}:{next_record}")
            offset = next_record
            continue
        version = data[offset + 4]
        kind = data[offset + 5]
        payload_len = struct.unpack_from("<H", data, offset + 6)[0]
        total = RECORD_HEADER_SIZE + payload_len + 2
        if version != 1 or payload_len > MAX_PAYLOAD:
            warnings.append(f"invalid record header at byte {offset}")
            offset += 1
            continue
        if len(data) - offset < total:
            warnings.append(f"truncated record at byte {offset}")
            break
        record = data[offset:offset + total]
        crc_offset = total - 2
        wanted = struct.unpack_from("<H", record, crc_offset)[0]
        if wanted != crc16(record[:crc_offset]):
            warnings.append(f"CRC mismatch at byte {offset}")
            offset += 1
            continue
        try:
            decoded = decode_payload(
                kind, record[RECORD_HEADER_SIZE:crc_offset])
        except ValueError as error:
            warnings.append(f"invalid telemetry at byte {offset}: {error}")
            offset += total
            continue
        records.append(decoded)
        offset = start + total
    return records, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    try:
        records, warnings = decode_bytes(args.log.read_bytes())
    except (OSError, ValueError) as error:
        print(f"decode failed: {error}", file=sys.stderr)
        return 1
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    for record in records:
        print(json.dumps(record, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
