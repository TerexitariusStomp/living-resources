# SPDX-License-Identifier: AGPL-3.0-or-later
"""Route the generated EcoCell v3 PCB with FreeRouting and verify it.

Pipeline: DSN export -> freerouting-cli autoroute -> SES import ->
silkscreen tidy -> save -> KiCad DRC. Requires zero unrouted connections,
zero error-level DRC violations, and schematic parity. Cosmetic warnings
remain visible in the full report; this is not a substitute for RF/DFM review.

Requires freerouting-cli (https://github.com/freerouting/freerouting);
set FREEROUTING or it defaults to ~/.local/opt/freerouting-cli.
"""

import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
ELEC = os.path.normpath(os.path.join(
    HERE, "..", "..", "hardware", "release", "v3", "electrical"))
BOARD = os.path.join(ELEC, "ecocell-v3.kicad_pcb")
DSN = os.path.join(ELEC, "ecocell-v3.dsn")
SES = os.path.join(ELEC, "ecocell-v3.ses")
DRC = os.path.join(ELEC, "drc-report.txt")
FREEROUTING = os.environ.get(
    "FREEROUTING", os.path.expanduser("~/.local/opt/freerouting-cli"))

MAIN_POWER_NETS = (
    "BAT_VM", "SYS_3V3", "VBAT_RAW", "VBAT_SNS", "VIN_5V",
    "VIN_RAW", "VIN_SENSE", "VSYS_OR",
)
AUX_POWER_NETS = (
    "CAM_1V2", "CAM_2V8", "CAM_3V3", "LORA_3V3", "SENSOR_3V3",
)
MIN_TRACK_WIDTH_MM = {
    **{net: 0.1 for net in MAIN_POWER_NETS},
    **{net: 0.1 for net in AUX_POWER_NETS},
}


def configure_routing_netclasses(board):
    settings = board.GetDesignSettings().m_NetSettings
    classes = settings.GetNetclasses()
    for name, width in (("MainPower", 0.2), ("AuxPower", 0.12)):
        netclass = pcbnew.NETCLASS(name, True)
        netclass.SetClearance(pcbnew.FromMM(0.1))
        netclass.SetTrackWidth(pcbnew.FromMM(width))
        netclass.SetViaDiameter(pcbnew.FromMM(0.6))
        netclass.SetViaDrill(pcbnew.FromMM(0.3))
        classes[name] = netclass
    settings.SetNetclasses(classes)
    for net in MAIN_POWER_NETS:
        settings.SetNetclassPatternAssignment(net, "MainPower")
    for net in AUX_POWER_NETS:
        settings.SetNetclassPatternAssignment(net, "AuxPower")


def check_power_track_widths(board):
    violations = []
    for item in board.GetTracks():
        required = MIN_TRACK_WIDTH_MM.get(item.GetNetname())
        if required is None or isinstance(item, pcbnew.PCB_VIA):
            continue
        actual = pcbnew.ToMM(item.GetWidth())
        if actual + 1e-6 < required:
            violations.append(
                f"{item.GetNetname()}: {actual:.3f} mm < {required:.3f} mm")
    if violations:
        raise ValueError("power track width violations: " + "; ".join(violations))


# Reference-field positions/rotations that keep silk clear of copper,
# other silk, and the board edge after routing.
REF_FIXES = {
    "U_BPROT": ((94.0, 62.5), None),
    "U_ISNS": ((56.5, 62.0), None),
    "J_PIR": ((13.0, 56.5), None),
    "MK1": ((20.0, 58.8), None),
    "J_ANT_LORA": ((107.6, 8.5), 90.0),
    "C1": ((44.5, 29.4), None), "C2": ((48.0, 29.4), None),
    "C3": ((62.0, 29.4), None), "C4": ((65.5, 29.4), None),
    "C5": ((69.0, 29.4), None), "C6": ((56.0, 61.2), None),
    "C7": ((67.5, 65.4), None), "C8": ((48.0, 61.0), None),
    "C9": ((71.5, 49.7), None), "C10": ((33.0, 14.3), None),
    "C11": ((33.0, 20.9), None), "C12": ((36.0, 23.8), None),
    "C13": ((94.0, 27.2), None), "C14": ((20.0, 61.0), None),
    "C15": ((29.0, 61.4), None), "C16": ((36.0, 60.9), None),
    "C17": ((44.0, 61.0), None), "C18": ((35.5, 53.4), None),
    "C19": ((82.0, 47.2), None), "C20": ((80.0, 65.2), None),
    "C21": ((91.0, 68.3), None), "C24": ((85.0, 66.2), None),
    "R1": ((24.0, 60.0), None), "R2": ((28.0, 60.0), None),
    "R3": ((95.0, 62.2), None), "R4": ((90.0, 64.2), None),
    "R5": ((33.0, 58.0), None), "R6": ((40.0, 58.0), None),
    "F1": ((14.0, 63.9), None), "D1": ((8.0, 63.9), None),
    "J_S3_ANT": ((6.5, 1.8), 90.0),
    "Y1": ((12.0, 7.0), None), "L1": ((15.8, 8.8), None),
    "C25": ((10.8, 17.1), None), "C26": ((12.0, 22.6), None),
    "C27": ((21.3, 10.7), None), "C28": ((21.3, 18.8), None),
    "C29": ((19.3, 7.7), None), "C30": ((21.8, 7.7), None),
    "C31": ((24.5, 6.4), None), "C32": ((10.6, 9.6), None),
    "C33": ((17.0, 6.4), None), "C34": ((26.6, 9.9), None),
    "R7": ((24.0, 9.9), None), "R8": ((24.0, 13.2), None),
    "R9": ((24.0, 16.2), None), "R10": ((24.0, 19.0), None),
    "R11": ((8.8, 11.6), None),
}


def main():
    board = pcbnew.LoadBoard(BOARD)
    configure_routing_netclasses(board)
    assert pcbnew.ExportSpecctraDSN(board, DSN), "DSN export failed"
    r = subprocess.run(
        [FREEROUTING, "-de", DSN, "-do", SES,
         "--router.autorouter.max_passes=200"],
        capture_output=True, text=True, timeout=3600)
    sys.stdout.write(r.stdout[-3000:])
    if r.returncode != 0 or "0 unrouted" not in r.stdout:
        sys.exit("freerouting did not complete cleanly")
    assert pcbnew.ImportSpecctraSES(board, SES), "SES import failed"
    try:
        check_power_track_widths(board)
    except ValueError as exc:
        sys.exit(str(exc))
    for t in board.GetDrawings():
        if isinstance(t, pcbnew.PCB_TEXT) and "KEEPOUT" in t.GetText():
            t.SetLayer(pcbnew.Cmts_User)
    for ref, (pos, angle) in REF_FIXES.items():
        f = board.FindFootprintByReference(ref).Reference()
        f.SetPosition(pcbnew.VECTOR2I_MM(*pos))
        if angle is not None:
            f.SetTextAngleDegrees(angle)
    # GND pour on both signal layers; islands <2 mm^2 are stripped.
    gnd = board.FindNet("GND")
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        board.Add(z)
        z.SetNet(gnd)
        z.SetLayer(layer)
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(pcbnew.FromMM(0.25))
        z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.2))
        z.SetMinThickness(pcbnew.FromMM(0.25))
        z.SetLocalClearance(pcbnew.FromMM(0.3))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetMinIslandArea(pcbnew.FromMM(2.0))
        o = z.Outline()
        o.NewOutline()
        for x, y in ((0.3, 0.3), (109.7, 0.3), (109.7, 79.7), (0.3, 79.7)):
            o.Append(pcbnew.VECTOR2I_MM(x, y))
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(BOARD)
    full_report = os.path.join(ELEC, "drc-report-all.txt")
    r = subprocess.run(
        ["kicad-cli", "pcb", "drc", BOARD, "--severity-all",
         "-o", full_report, "--format", "report"],
        capture_output=True, text=True)
    sys.stdout.write(r.stdout + r.stderr)
    r = subprocess.run(
        ["kicad-cli", "pcb", "drc", BOARD, "--severity-error",
         "--schematic-parity", "--exit-code-violations",
         "-o", DRC, "--format", "report"],
        capture_output=True, text=True)
    sys.stdout.write(r.stdout + r.stderr)
    if r.returncode != 0:
        sys.exit("error-level DRC or schematic parity failures; see " + DRC)
    if "Found 0 DRC violations" not in open(DRC).read():
        sys.exit("error-level DRC violations remain; see " + DRC)
    print("route_v3: routed board has no DRC errors")


if __name__ == "__main__":
    main()
