#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Trim audited v3 copper stubs, close PDM joins, and clear clipped USB silk.

This narrowly scoped ECO is guarded by stable board-item UUIDs and exact net
checks. It uses S-expression text so it does not depend on pcbnew's Python ABI.
Run without replacing the authoritative files first, and DRC the output.
"""

import argparse
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PCB = ROOT / "hardware/release/v3/electrical/ecocell-v3.kicad_pcb"
DEFAULT_FP = ROOT / "hardware/release/v3/lib.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod"

TRIM_TRACKS = {
    "10e3c3e9-0377-45f9-bdfa-a5f22e741660": (
        '(net "SENSOR_3V3")',
        "\t(segment\n"
        "\t\t(start 28.1461 57.8733)\n"
        "\t\t(end 22.7283 57.8733)\n"
        "\t\t(width 0.2)\n"
        '\t\t(layer "F.Cu")\n'
        '\t\t(net "SENSOR_3V3")\n'
        '\t\t(uuid "10e3c3e9-0377-45f9-bdfa-a5f22e741660")\n'
        "\t)",
    ),
    "9c06d5c2-df08-4980-bcc2-f7b69531fb4b": (
        '(net "CC2_RD")',
        "\t(segment\n"
        "\t\t(start 26.4676 65.2941)\n"
        "\t\t(end 26.4676 69.7938)\n"
        "\t\t(width 0.12)\n"
        '\t\t(layer "B.Cu")\n'
        '\t\t(net "CC2_RD")\n'
        '\t\t(uuid "9c06d5c2-df08-4980-bcc2-f7b69531fb4b")\n'
        "\t)",
    ),
    "cc3ec770-a37b-44f2-9741-94d4bb6e346f": (
        '(net "CC2_RD")',
        "\t(segment\n"
        "\t\t(start 24.5052 71.7562)\n"
        "\t\t(end 23.5137 71.7562)\n"
        "\t\t(width 0.12)\n"
        '\t\t(layer "B.Cu")\n'
        '\t\t(net "CC2_RD")\n'
        '\t\t(uuid "cc3ec770-a37b-44f2-9741-94d4bb6e346f")\n'
        "\t)",
    ),
}
BOARD_SILK_UUIDS = {
    "af07e7f4-e16c-4bf2-b4bc-6bbcb6527e5b",
    "fa69c0af-ff07-43da-8bad-e861a889ae32",
    "61d61327-4494-40a5-a2dd-a68ffb67d8ac",
}
FOOTPRINT_SILK_UUIDS = {
    "7abeef8d-db92-4e88-b3d6-7c7e4efa4938",
    "f40329f5-4d09-479c-8f81-97fdcd13c5cd",
    "bd122681-67e3-4c23-b564-57e345c7c818",
}
REPAIR_SEGMENTS = (
    (
        "fdb3a917-e7bd-5c8b-9cae-6f7839cf933c",
        "PDM_CLK",
        (23.089, 55.0794),
        (23.6777, 55.0794),
    ),
    (
        "8ab378e7-82e3-5e1e-982e-a3790c740f35",
        "PDM_DATA",
        (22.355, 54.8577),
        (22.5643, 54.8577),
    ),
)


def remove_node_by_uuid(text, uuid, node_type, required_text=None):
    marker = f'(uuid "{uuid}")'
    marker_at = text.find(marker)
    if marker_at < 0:
        return text, False
    start = text.rfind(f"({node_type}", 0, marker_at)
    if start < 0:
        raise ValueError(f"{uuid}: could not locate {node_type} node")
    line_start = text.rfind("\n", 0, start) + 1
    if not text[line_start:start].strip():
        start = line_start
    depth = 0
    in_string = False
    escaped = False
    end = None
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                end = index + 1
                break
    if end is None:
        raise ValueError(f"{uuid}: unterminated {node_type} node")
    block = text[start:end]
    if required_text and required_text not in block:
        raise ValueError(f"{uuid}: expected content missing from {node_type}")
    if end < len(text) and text[end] == "\n":
        end += 1
    return text[:start] + text[end:], True


def replace_node_by_uuid(text, uuid, node_type, required_text, replacement):
    marker = f'(uuid "{uuid}")'
    marker_at = text.find(marker)
    if marker_at < 0:
        return text, False
    start = text.rfind(f"({node_type}", 0, marker_at)
    if start < 0:
        raise ValueError(f"{uuid}: could not locate {node_type} node")
    line_start = text.rfind("\n", 0, start) + 1
    if not text[line_start:start].strip():
        start = line_start
    depth = 0
    in_string = False
    escaped = False
    end = None
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                end = index + 1
                break
    if end is None:
        raise ValueError(f"{uuid}: unterminated {node_type} node")
    block = text[start:end]
    if required_text not in block:
        raise ValueError(f"{uuid}: expected content missing from {node_type}")
    if end < len(text) and text[end] == "\n":
        end += 1
        replacement = replacement.rstrip("\n") + "\n"
    return text[:start] + replacement + text[end:], True


def segment_text(uuid, net, start, end):
    return (
        "\t(segment\n"
        f"\t\t(start {start[0]} {start[1]})\n"
        f"\t\t(end {end[0]} {end[1]})\n"
        "\t\t(width 0.12)\n"
        '\t\t(layer "F.Cu")\n'
        f'\t\t(net "{net}")\n'
        f'\t\t(uuid "{uuid}")\n'
        "\t)\n"
    )


def clean_board(text):
    for uuid, (net_marker, replacement) in TRIM_TRACKS.items():
        text, _ = replace_node_by_uuid(
            text, uuid, "segment", net_marker, replacement)

    for uuid in BOARD_SILK_UUIDS:
        text, _ = remove_node_by_uuid(
            text, uuid, "fp_line", '(layer "F.SilkS")')

    for uuid, net, start, end in REPAIR_SEGMENTS:
        marker = f'(uuid "{uuid}")'
        if marker in text:
            # Already applied: verify the generated segment is exactly right.
            node_at = text.rfind("(segment", 0, text.index(marker))
            close = text.find("\n\t)", node_at)
            block = text[node_at:close + 3] if close >= 0 else ""
            expected = segment_text(uuid, net, start, end).strip()
            if block.strip() != expected:
                raise ValueError(f"{uuid}: existing repair segment differs")
            continue
        anchor = '\n\t(embedded_fonts no)\n)'
        if anchor not in text:
            raise ValueError("board footer anchor not found")
        text = text.replace(
            anchor,
            "\n" + segment_text(uuid, net, start, end) + "\t(embedded_fonts no)\n)",
            1,
        )
    return text


def clean_footprint(text):
    for uuid in FOOTPRINT_SILK_UUIDS:
        text, _ = remove_node_by_uuid(
            text, uuid, "fp_line", '(layer "F.SilkS")')
    return text


def atomic_write(path, text):
    path = Path(path)
    if not path.parent.is_dir():
        raise ValueError(f"output directory does not exist: {path.parent}")
    with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", newline="\n", dir=path.parent,
            delete=False) as stream:
        stream.write(text)
        temporary = Path(stream.name)
    os.replace(temporary, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pcb-in", type=Path, default=DEFAULT_PCB)
    parser.add_argument("--pcb-out", type=Path, required=True)
    parser.add_argument("--footprint-in", type=Path, default=DEFAULT_FP)
    parser.add_argument("--footprint-out", type=Path, required=True)
    args = parser.parse_args()
    pcb_text = clean_board(args.pcb_in.read_text(encoding="utf-8"))
    footprint_text = clean_footprint(
        args.footprint_in.read_text(encoding="utf-8"))
    atomic_write(args.pcb_out, pcb_text)
    atomic_write(args.footprint_out, footprint_text)
    print(f"wrote candidate PCB: {args.pcb_out}")
    print(f"wrote candidate USB footprint: {args.footprint_out}")


if __name__ == "__main__":
    main()
