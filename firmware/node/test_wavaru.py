# SPDX-License-Identifier: AGPL-3.0-or-later
"""Desktop test for wavaru — runs under CPython, never on-device."""

import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wavaru  # noqa: E402


class NullMic:
    def read(self, nbytes):
        return bytes(nbytes)


def _chunks(b):
    i, out = 12, []
    while i + 8 <= len(b):
        cid, sz = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        out.append((cid, sz))
        i += 8 + sz + (sz & 1)
    return out


class WavAruTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.rec = wavaru.ARURecorder(NullMic(), self.dir,
                                    {"prefix": "TEST", "rate": 24000,
                                     "lat": "33.1", "lon": "-115.8",
                                     "mics": "OMNI"})

    def test_wav_layout_and_guano(self):
        name = self.rec.record(2)
        self.assertTrue(name.startswith("TEST_"))
        self.assertTrue(name.endswith(".wav"))
        b = Path(self.dir, name).read_bytes()
        self.assertEqual(b[:4], b"RIFF")
        self.assertEqual(b[8:12], b"WAVE")
        riff_sz = struct.unpack("<I", b[4:8])[0]
        self.assertEqual(riff_sz, len(b) - 8)
        chunks = _chunks(b)
        ids = [c[0] for c in chunks]
        self.assertIn(b"fmt ", ids)
        self.assertIn(b"guan", ids)
        self.assertEqual(ids[-1], b"data")
        # data size = 24000 * 2s * 1ch * 16bit
        self.assertEqual(chunks[-1][1], 24000 * 2 * 2)
        guan = b[b.index(b"guan") + 8:
                 b.index(b"guan") + 8 + chunks[1][1]]
        self.assertIn(b"GUANO|Version: 1.0", guan)
        self.assertIn(b"Model: EcoCell-A", guan)
        self.assertIn(b"Samplerate: 24000", guan)

    def test_rate_table(self):
        with self.assertRaises(ValueError):
            wavaru.ARURecorder(NullMic(), self.dir, {"rate": 12345})
        for r in wavaru.SPEC_RATES:
            wavaru.ARURecorder(NullMic(), self.dir, {"rate": r})

    def test_csv_summary(self):
        self.rec.record(1, power_v="4.1", temp_c="21")
        self.rec.record(1)
        rows = Path(self.dir, "summary.csv").read_text().splitlines()
        self.assertEqual(len(rows), 3)          # header + 2 takes
        self.assertIn("power_v", rows[0])
        self.assertIn("4.1", rows[1])
        self.assertIn("OMNI", rows[1])

    def test_streaming_mic_data(self):
        class SeqMic:
            def __init__(self):
                self.n = 0

            def read(self, n):
                d = bytes((self.n + i) % 256 for i in range(n))
                self.n += n
                return d
        rec = wavaru.ARURecorder(SeqMic(), self.dir, {"rate": 8000})
        name = rec.record(1)
        b = Path(self.dir, name).read_bytes()
        self.assertIn(b"\x00\x01\x02\x03", b)   # real frames landed


if __name__ == "__main__":
    unittest.main()
