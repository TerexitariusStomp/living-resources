# SPDX-License-Identifier: AGPL-3.0-or-later
"""wavaru — ARU product mode: standard WAV + GUANO recorder files.

The node spool (SDBuffer) streams sealed PCM chunks for the networked
lane; ARU mode is the procurement product — plain .wav a field tech
pulls and drops into Kaleidoscope like any commercial recorder. Runs
beside the spool: same MicCapture, same duty-cycle windows, different
file contract.

Sim-safe: on the desktop it writes real WAV files filled with silence.
"""

try:
    import utime as time
except ImportError:
    import time  # desktop sim

try:
    import uos as os
except ImportError:
    import os

try:
    import ustruct as struct
except ImportError:
    import struct

try:
    import ujson as json
except ImportError:
    import json

# incumbent-compatible sample-rate table (samples/s). The v2 LP domain
# adds 192k/384k for the bat SKUs; this table is the bid-spec minimum.
SPEC_RATES = (8000, 12000, 16000, 22050, 24000, 32000,
              44100, 48000, 96000)

MODEL = "EcoCell-A"
FIRMWARE = "wavaru-1.0"

# GUANO metadata chunk (guano.md): a WAV chunk id 'guan' whose payload
# is UTF-8 'Field: value' lines, first line 'GUANO|Version: 1.0'.
def guano_bytes(fields):
    """Bytes for a 'guan' chunk (incl. header, padded to even length)."""
    lines = ["GUANO|Version: 1.0"]
    lines += ["%s: %s" % (k, v) for k, v in fields]
    payload = ("\n".join(lines) + "\n").encode()
    pad = b"\x00" if len(payload) % 2 else b""
    return b"guan" + struct.pack("<I", len(payload)) + payload + pad


def wav_open(path, nframes, rate, channels, bits=16, extra=b""):
    """Open `path` and write RIFF+fmt + `extra` chunks + data header.
    `extra` (e.g. guan) is included in the RIFF size. Caller appends
    `nframes * channels * bits//8` frame bytes then closes."""
    block = channels * bits // 8
    data_sz = nframes * block
    riff_sz = 4 + (8 + 16) + len(extra) + (8 + data_sz)
    f = open(path, "wb")
    f.write(b"RIFF" + struct.pack("<I", riff_sz) + b"WAVE")
    f.write(b"fmt " + struct.pack("<IHHIIHH", 16, 1, channels,
                                  rate, rate * block, block, bits))
    f.write(extra)
    f.write(b"data" + struct.pack("<I", data_sz))
    return f


def aru_filename(prefix, t=None):
    """PREFIX_YYYYMMDD_HHMMSS.wav — the convention Kaleidoscope shows."""
    t = t or time.localtime()
    return "%s_%04d%02d%02d_%02d%02d%02d.wav" % (
        prefix, t[0], t[1], t[2], t[3], t[4], t[5])


def _ts(t):
    return "%04d-%02d-%02d %02d:%02d:%02d" % t[:6]


def _csv_log(path, row):
    try:
        os.stat(path)
        exists = True
    except OSError:
        exists = False
    with open(path, "ab") as f:
        if not exists:
            f.write(b"date,time,lat,lon,power_v,temp_c,files,mics\n")
        f.write((",".join(str(x) for x in row) + "\n").encode())


class ARURecorder:
    """Scheduled WAV recorder. cfg = /sd/aru.json::

      {"prefix": "SITE", "rate": 24000, "channels": 1,
       "lat": 33.1, "lon": -115.8, "mics": "OMNI",
       "windows": [[4, 8], [18, 21]]}   # hour spans; [] = continuous
    """

    def __init__(self, mic, outdir="/sd/aru", cfg=None):
        self.mic = mic
        self.outdir = outdir
        self.cfg = cfg or {}
        self.prefix = self.cfg.get("prefix", "ECOCELL")
        self.rate = self.cfg.get("rate", 48000)
        if self.rate not in SPEC_RATES:
            raise ValueError("rate must be in SPEC_RATES")
        self.channels = self.cfg.get("channels", 1)
        self._seq = 0

    def _guano(self):
        return guano_bytes([
            ("Make", "Treetable LLC"),
            ("Model", MODEL),
            ("Firmware Version", FIRMWARE),
            ("Timestamp", _ts(time.localtime())),
            ("Loc Position", "%s %s" % (self.cfg.get("lat", ""),
                                        self.cfg.get("lon", ""))),
            ("Samplerate", self.rate),
        ])

    def record(self, seconds, power_v="", temp_c=""):
        """Capture `seconds` of audio into one GUANO-tagged .wav.
        Returns the filename written."""
        name = aru_filename(self.prefix)
        f = wav_open(self.outdir + "/" + name,
                     self.rate * seconds, self.rate, self.channels,
                     16, self._guano())
        remaining = self.rate * self.channels * 2 * seconds
        step = self.rate * self.channels * 2      # ~1 s chunks
        while remaining > 0:
            n = min(step, remaining)
            data = self.mic.read(n) or bytes(n)
            f.write(data[:n])
            remaining -= n
        f.close()
        t = _ts(time.localtime()).split(" ")
        _csv_log(self.outdir + "/summary.csv",
                 [t[0], t[1], self.cfg.get("lat", ""),
                  self.cfg.get("lon", ""), power_v, temp_c,
                  self._seq, self.cfg.get("mics", "")])
        self._seq += 1
        return name


def load_cfg(path="/sd/aru.json"):
    try:
        with open(path, "rb") as f:
            return json.loads(f.read())
    except Exception:
        return {}
