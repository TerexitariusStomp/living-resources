#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""power_profile — turn bench power measurements into datasheet numbers.

Feeds a CSV of current samples (timestamp_s, mA, state) from a PPK2 /
INA219 / bench DMM and emits the runtime table a bid datasheet needs:
average draw per state, then projected runtime on the battery configs
the recurring federal specs name.

    python3 tools/bench/power_profile.py samples.csv
    python3 tools/bench/power_profile.py samples.csv --duty 0.25

Samples must be labeled by state via the 'state' column:
  record | uplink | sleep | idle
"""

import argparse
import csv
import sys

# usable watt-hours per config (name: (Wh, note))
BATTERIES = {
    "8xAA alkaline":   (36.0, "WDFW spec chemistry"),
    "8xAA NiMH":       (24.0, "rechargeable AA path"),
    "2x18650":         (26.0, "min Li-ion config"),
    "6x18650":         (79.0, "max Li-ion config — FS spec"),
    "Li-SOCl2 pack":   (45.0, "retrieval-only missions"),
    "2W solar+18650":  (None,  "unlimited — harvest >= load"),
}

SPEC_LINES = {
    "WDFW 530h (8xAA)":      ("8xAA alkaline", 530.0),
    "FS 1200h (18650)":      ("2x18650", 1200.0),
    "SM-Mini2 ref (6x18650)": ("6x18650", 1330.0),
}


def load(path):
    rows = {s: [] for s in ("record", "uplink", "sleep", "idle")}
    with open(path) as f:
        for r in csv.DictReader(f):
            state = r["state"].strip().lower()
            if state in rows:
                rows[state].append(float(r["mA"]))
    return rows


def avg_ma(samples, state, default=0.0):
    xs = samples[state]
    return sum(xs) / len(xs) if xs else default


def project(avg_w, wh):
    return wh / (avg_w / 1000.0) if wh else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("samples")
    ap.add_argument("--volts", type=float, default=3.3,
                    help="rail voltage for mA->mW (default 3.3)")
    ap.add_argument("--duty", type=float, default=1.0,
                    help="record duty fraction; 1.0 = continuous")
    args = ap.parse_args()

    s = load(args.samples)
    v = args.volts
    mw = {st: avg_ma(s, st) * v for st in s}
    for st in ("record", "sleep"):
        if not s[st]:
            sys.exit("error: no '%s' samples in %s" % (st, args.samples))

    # continuous mode = record all the time; duty mode blends record/sleep
    cont_w = mw["record"]
    duty_w = mw["record"] * args.duty + mw["sleep"] * (1 - args.duty)

    print("EcoCell power profile  (rail %.1f V)" % v)
    print("-" * 62)
    for st in s:
        if s[st]:
            print("  %-7s %7.2f mA  %8.2f mW  (%d samples)"
                  % (st, mw[st] / v, mw[st], len(s[st])))
    print("-" * 62)
    print("  continuous avg %8.2f mW" % cont_w)
    print("  duty %.0f%% avg   %8.2f mW" % (args.duty * 100, duty_w))
    print()
    print("  %-18s %14s %14s" % ("battery", "continuous", "duty %.0f%%"
                                 % (args.duty * 100)))
    print("  " + "-" * 48)
    for name, (wh, note) in BATTERIES.items():
        c = project(cont_w, wh)
        d = project(duty_w, wh)
        c = ("%.0f h" % c) if c else "n/a (solar)"
        d = ("%.0f h" % d) if d else "unlimited"
        print("  %-18s %14s %14s  # %s" % (name, c, d, note))
    print()
    print("  spec check")
    print("  " + "-" * 48)
    for line, (batt, target) in SPEC_LINES.items():
        got = project(cont_w, BATTERIES[batt][0])
        mark = "PASS" if got and got >= target else "CHECK"
        print("  [%s] %-24s target %5.0f h — est %.0f h"
              % (mark, line, target, got or 0))


if __name__ == "__main__":
    main()
