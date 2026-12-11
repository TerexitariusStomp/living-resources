#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check that the generated Ocean schematic netlist matches the PCB pads."""

import argparse
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew

from gen_ocean_sch import DEFAULT_BOARD, DEFAULT_OUTPUT, footprint_name


CHARGER_CE_EXPECTED_NET = "VIN"


def expected_from_board(board_path):
    board = pcbnew.LoadBoard(str(board_path))
    components = {}
    nets = {}
    for footprint in board.GetFootprints():
        ref = str(footprint.GetReference())
        if ref.startswith("FID") or ref == "REF**":
            continue
        components[ref] = (
            str(footprint.GetValue()),
            footprint_name(footprint),
        )
        for pad in footprint.Pads():
            name = str(pad.GetNetname())
            if name:
                nets[(ref, str(pad.GetPadName()))] = name.lstrip("/")
    return components, nets


def actual_from_schematic(schematic_path):
    with tempfile.TemporaryDirectory(prefix="ocean-sch-netlist-") as temp:
        output = Path(temp) / "schematic.xml"
        result = subprocess.run(
            [
                "kicad-cli",
                "sch",
                "export",
                "netlist",
                "--format",
                "kicadxml",
                "-o",
                str(output),
                str(schematic_path),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode:
            raise RuntimeError(result.stderr or result.stdout)
        root = ET.parse(output).getroot()

    components = {}
    schematic_to_pcb_ref = {}
    for component in root.findall(".//components/comp"):
        pcb_ref = next(
            (
                field.text or ""
                for field in component.findall("./fields/field")
                if field.get("name") == "PCB_REF"
            ),
            "",
        )
        if not pcb_ref:
            raise ValueError(
                f"{component.get('ref')} has no PCB_REF cross-reference"
            )
        schematic_to_pcb_ref[component.get("ref")] = pcb_ref
        components[pcb_ref] = (
            component.findtext("value", default=""),
            component.findtext("footprint", default=""),
        )

    nets = {}
    for net in root.findall(".//nets/net"):
        name = (net.get("name") or "").lstrip("/")
        if name.startswith("unconnected-"):
            continue
        for node in net.findall("node"):
            schematic_ref = node.get("ref")
            pcb_ref = schematic_to_pcb_ref.get(schematic_ref)
            if not pcb_ref:
                raise ValueError(
                    f"netlist node {schematic_ref}.{node.get('pin')} "
                    "has no PCB_REF cross-reference"
                )
            key = (pcb_ref, node.get("pin"))
            if key in nets and nets[key] != name:
                raise ValueError(f"{key} appears on multiple schematic nets")
            nets[key] = name
    return components, nets


def check_charger_temperature_eco(board_path):
    board = pcbnew.LoadBoard(str(board_path))
    footprints = {
        str(fp.GetReference()): fp for fp in board.GetFootprints()
    }

    def get_pad(ref, number):
        fp = footprints.get(ref)
        if fp is None:
            raise SystemExit(f"FAIL: charger TEMP ECO footprint missing: {ref}")
        for pad in fp.Pads():
            if str(pad.GetPadName()) == str(number):
                return pad
        raise SystemExit(f"FAIL: charger TEMP ECO pad missing: {ref}.{number}")

    required_nets = {
        ("U_CHG", "1"): "NTC",
        ("R_NTC", "1"): "NTC",
        ("R_NTCU", "1"): "VIN",
        ("R_NTCU", "2"): "NTC",
        ("J_BAT", "3"): "NTC",
    }
    for key, net in required_nets.items():
        actual = str(get_pad(*key).GetNetname())
        if actual != net:
            raise SystemExit(
                f"FAIL: charger TEMP ECO {key[0]}.{key[1]} net is "
                f"{actual or 'unconnected'}, expected {net}"
            )

    expected_values = {
        "R_NTC": "44.2k",
        "R_NTCU": "4.75k",
        "R_PROG": "5.6k",
    }
    for ref, value in expected_values.items():
        actual = str(footprints[ref].GetValue())
        if actual != value:
            raise SystemExit(
                f"FAIL: charger safety ECO {ref} value is {actual}, expected {value}"
            )
    if "B3B-XH-A" not in str(footprints["J_BAT"].GetFPID().GetLibItemName()):
        raise SystemExit("FAIL: J_BAT is not the 3-pin XH pack-NTC connector")

    connectivity = board.GetConnectivity()

    def copper_connected(first, second):
        first_items = {
            item.m_Uuid.AsString()
            for item in connectivity.GetConnectedItems(first)
        }
        return second.m_Uuid.AsString() in first_items

    temp_pad = get_pad("U_CHG", "1")
    for ref, number in (("J_BAT", "3"), ("R_NTCU", "2"), ("R_NTC", "1")):
        if not copper_connected(temp_pad, get_pad(ref, number)):
            raise SystemExit(
                f"FAIL: no copper connectivity from U_CHG.1 TEMP to {ref}.{number}"
            )
    if not copper_connected(get_pad("R_NTCU", "1"), get_pad("U_CHG", "4")):
        raise SystemExit("FAIL: no copper connectivity from R_NTCU.1 to charger VIN")
    print("PASS: TP4056 TEMP divider, pack-NTC input, and reduced charge current are present")


def check_programming_access_eco(board_path):
    board = pcbnew.LoadBoard(str(board_path))
    footprints = {
        str(fp.GetReference()): fp for fp in board.GetFootprints()
    }

    def get_pad(ref, number):
        fp = footprints.get(ref)
        if fp is None:
            raise SystemExit(f"FAIL: programming-access footprint missing: {ref}")
        for pad in fp.Pads():
            if str(pad.GetPadName()) == str(number):
                return pad
        raise SystemExit(f"FAIL: programming-access pad missing: {ref}.{number}")

    required_nets = {
        ("U_MCU", "3"): "EN",
        ("U_MCU", "27"): "IO0",
        ("TP_EN", "1"): "EN",
        ("TP_BOOT", "1"): "IO0",
    }
    for key, net in required_nets.items():
        actual = str(get_pad(*key).GetNetname())
        if actual != net:
            raise SystemExit(
                f"FAIL: programming-access {key[0]}.{key[1]} net is "
                f"{actual or 'unconnected'}, expected {net}"
            )

    connectivity = board.GetConnectivity()

    def copper_connected(first, second):
        first_items = {
            item.m_Uuid.AsString()
            for item in connectivity.GetConnectedItems(first)
        }
        return second.m_Uuid.AsString() in first_items

    for testpoint, mcu_pad in (("TP_EN", "3"), ("TP_BOOT", "27")):
        if not copper_connected(get_pad(testpoint, "1"), get_pad("U_MCU", mcu_pad)):
            raise SystemExit(
                f"FAIL: no copper connectivity from {testpoint}.1 to U_MCU.{mcu_pad}"
            )
    print("PASS: EN and GPIO0/IO0 are exposed on routed programming test pads")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=Path, default=DEFAULT_BOARD)
    parser.add_argument("--schematic", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    expected_components, expected_nets = expected_from_board(args.board)
    actual_components, actual_nets = actual_from_schematic(args.schematic)
    errors = []

    if expected_components != actual_components:
        for ref in sorted(set(expected_components) | set(actual_components)):
            expected = expected_components.get(ref)
            actual = actual_components.get(ref)
            if expected != actual:
                errors.append(
                    f"component {ref}: schematic={actual!r}, PCB={expected!r}"
                )

    for key in sorted(set(expected_nets) | set(actual_nets)):
        expected = expected_nets.get(key)
        actual = actual_nets.get(key)
        if expected != actual:
            errors.append(
                f"{key[0]}.{key[1]}: schematic={actual!r}, PCB={expected!r}"
            )

    if errors:
        print("\n".join(errors))
        raise SystemExit(f"FAIL: {len(errors)} schematic/PCB mismatch(es)")
    print(
        f"PASS: {len(expected_components)} components and "
        f"{len(expected_nets)} connected pads match"
    )
    ce_net = expected_nets.get(("U_CHG", "8"))
    if ce_net != CHARGER_CE_EXPECTED_NET:
        actual_net = ce_net or "unconnected"
        raise SystemExit(
            "FAIL: U_CHG.8 is TP4056 CE; the routed ECO requires "
            f"{CHARGER_CE_EXPECTED_NET}, but the PCB net is {actual_net}"
        )
    print(f"PASS: U_CHG.8 CE net is {CHARGER_CE_EXPECTED_NET}")
    check_charger_temperature_eco(args.board)
    check_programming_access_eco(args.board)


if __name__ == "__main__":
    main()
