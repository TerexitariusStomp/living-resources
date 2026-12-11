# SPDX-License-Identifier: AGPL-3.0-or-later
import struct
import unittest

from tools.firmware.decode_v3_spool import (
    FILE_MAGIC,
    decode_bytes,
    crc16,
)


def file_header():
    header = bytearray(16)
    header[:8] = FILE_MAGIC
    header[8] = 1
    struct.pack_into("<H", header, 14, crc16(header[:14]))
    return bytes(header)


def record(kind, payload):
    header = b"ECV3" + bytes([1, kind]) + struct.pack("<H", len(payload))
    content = header + payload
    return content + struct.pack("<H", crc16(content))


class SpoolDecoderTests(unittest.TestCase):
    def test_environment_record(self):
        payload = struct.pack(
            "<BBIIHhHihH", 1, 0, 9, 5678, 0x1F, 2150, 4500,
            101325, 2200, 123
        )
        records, warnings = decode_bytes(
            file_header() + record(0x11, payload)
        )
        self.assertFalse(warnings)
        self.assertEqual(records[0]["kind"], "ENV")
        self.assertEqual(records[0]["temp_c100"], 2150)
        self.assertEqual(records[0]["pressure_pa"], 101325)
        self.assertEqual(records[0]["lux_x10"], 123)

    def test_power_record_round_trip(self):
        payload = struct.pack(
            "<BBIIHHhBB", 1, 0, 7, 12345, 0x0F, 3912, -37, 1, 1
        )
        records, warnings = decode_bytes(
            file_header() + record(0x12, payload)
        )
        self.assertFalse(warnings)
        self.assertEqual(records[0]["kind"], "POWER")
        self.assertEqual(records[0]["sequence"], 7)
        self.assertEqual(records[0]["vbat_mv"], 3912)
        self.assertEqual(records[0]["ibus_ma"], -37)

    def test_torn_tail_preserves_prior_records(self):
        payload = struct.pack(
            "<BBIIHHhBB", 1, 0, 7, 12345, 0x0F, 3912, -37, 1, 1
        )
        log = file_header() + record(0x12, payload) + b"ECV3\x01"
        records, warnings = decode_bytes(log)
        self.assertEqual(len(records), 1)
        self.assertIn("truncated tail", warnings[0])

    def test_bad_file_header_refuses(self):
        with self.assertRaises(ValueError):
            decode_bytes(bytes(16))

    def test_resynchronizes_after_crc_damage(self):
        payload = struct.pack(
            "<BBIIHHhBB", 1, 0, 7, 12345, 0x0F, 3912, -37, 1, 1
        )
        broken = bytearray(record(0x12, payload))
        broken[-1] ^= 1
        log = file_header() + broken + record(0x12, payload)
        records, warnings = decode_bytes(log)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["sequence"], 7)
        self.assertTrue(warnings)


if __name__ == "__main__":
    unittest.main()
