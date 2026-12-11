#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generate an as-built connectivity schematic from the released PCB.

The Ocean schematic is a pin/net connectivity record, not a symbol-level
design source. It deliberately derives from the routed board so pin numbers,
values, and footprints cannot silently drift from the fabrication artifact.
"""

import argparse
import re
import uuid
from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BOARD = ROOT / "hardware/release/electrical/ecocell-ocean.kicad_pcb"
DEFAULT_OUTPUT = ROOT / "hardware/release/electrical/ecocell-ocean.kicad_sch"
PIN_PITCH = 2.54
PIN_STEP = PIN_PITCH * 2
SYMBOL_WIDTH = PIN_PITCH * 16


def quote(text):
    return '"' + str(text).replace("\\", "\\\\").replace('"', '\\"') + '"'


def clean_ref(ref):
    return re.sub(r"[^A-Za-z0-9_]", "_", ref)


def stable_uuid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"living-resources/ocean/{key}"))


def natural_ref(ref):
    match = re.match(r"([A-Za-z_]+)([0-9]*)", ref)
    return (
        match.group(1) if match else ref,
        int(match.group(2)) if match and match.group(2) else 0,
        ref,
    )


def footprint_name(footprint):
    item = str(footprint.GetFPID().GetLibItemName())
    if item == "Bosch_LGA-10_2x2mm_P0.5mm_BMP390":
        return "EcoCell:BMP390_LGA-10_2x2mm"
    libraries = [
        ROOT / "hardware/release/electrical/EcoCell.pretty",
        ROOT / "hardware/release/electrical/local-footprints.pretty",
        *Path("/usr/share/kicad/footprints").glob("*.pretty"),
    ]
    for library in libraries:
        if (library / f"{item}.kicad_mod").is_file():
            return f"{library.name.removesuffix('.pretty')}:{item}"
    return item


def pin_map(board):
    components = []
    for footprint in board.GetFootprints():
        ref = str(footprint.GetReference())
        if ref.startswith("FID") or ref == "REF**":
            continue

        pins = {}
        for pad in footprint.Pads():
            number = str(pad.GetPadName())
            net = str(pad.GetNetname())
            if number in pins and pins[number] != net:
                raise ValueError(
                    f"{ref}.{number} has multiple PCB nets: "
                    f"{pins[number]!r} and {net!r}"
                )
            pins[number] = net

        if not pins:
            continue
        components.append(
            {
                "ref": ref,
                "value": str(footprint.GetValue()),
                "footprint": footprint_name(footprint),
                "pins": sorted(
                    pins.items(),
                    key=lambda item: (
                        0,
                        int(item[0]),
                    ) if item[0].isdigit() else (1, item[0]),
                ),
            }
        )
    components.sort(key=lambda component: natural_ref(component["ref"]))
    return components


def make_symbol(component):
    ref = component["ref"]
    stem = clean_ref(ref)
    reference_prefix = component["reference_prefix"]
    pins = component["pins"]
    half = (len(pins) + 1) // 2
    height = max(half, len(pins) - half) * PIN_STEP + PIN_PITCH * 4
    top = height / 2
    body_width = SYMBOL_WIDTH
    value = component["value"]
    footprint = component["footprint"]

    lines = [
        f"\t\t(symbol {quote('gen:' + stem)} "
        "(pin_numbers (hide yes)) "
        "(pin_names (offset 0.508) (hide yes)) "
        "(exclude_from_sim no) (in_bom yes) (on_board yes)",
        f"\t\t\t(property \"Reference\" {quote(reference_prefix)} "
        f"(at 0 {top + PIN_PITCH * 2:g} 0) "
        "(effects (font (size 1.27 1.27))))",
        f"\t\t\t(property \"Value\" {quote(value)} "
        f"(at 0 {top + PIN_PITCH:g} 0) "
        "(effects (font (size 1.27 1.27))))",
        f"\t\t\t(property \"Footprint\" {quote(footprint)} (at 0 0 0) "
        "(effects (font (size 1.27 1.27)) (hide yes)))",
        "\t\t\t(property \"Datasheet\" \"~\" (at 0 0 0) "
        "(effects (font (size 1.27 1.27)) (hide yes)))",
        f"\t\t\t(symbol {quote(stem + '_0_1')}",
        f"\t\t\t\t(rectangle (start {-body_width / 2:g} "
        f"{top - PIN_PITCH * 2:g}) "
        f"(end {body_width / 2:g} {-top + PIN_PITCH * 2:g}) "
        "(stroke (width 0.254) (type default)) "
        "(fill (type background)))",
        "\t\t\t)",
        f"\t\t\t(symbol {quote(stem + '_1_1')}",
    ]

    for index, (number, _net) in enumerate(pins):
        left = index < half
        row = index if left else index - half
        side = -1 if left else 1
        x = side * (body_width / 2 + PIN_PITCH * 2)
        y = top - PIN_PITCH * 3 - row * PIN_STEP
        angle = 0 if left else 180
        lines.append(
            f"\t\t\t\t(pin passive line (at {x:g} {y:g} {angle}) "
            f"(length {PIN_PITCH * 2:g}) "
            f"(name {quote(number)} (effects (font (size 0.9 0.9)))) "
            f"(number {quote(number)} (effects (font (size 0.9 0.9)))))"
        )
    lines += ["\t\t\t)", "\t\t)"]
    return "\n".join(lines), half, top, body_width


def render(components, output):
    sheet_uuid = stable_uuid("sheet")
    header = [
        '(kicad_sch (version 20250114) (generator "gen_ocean_sch")',
        '\t(generator_version "10.0")',
        f'\t(uuid "{sheet_uuid}")',
        '\t(paper "A3")',
        '\t(title_block (title "EcoCell Ocean as-built connectivity") '
        '(company "living-resources") (rev "PCB-derived"))',
        "\t(lib_symbols",
    ]
    symbols = []
    instances = []
    labels = []
    columns = 5
    gap_x = 127.0
    gap_y = 152.4
    reference_counts = {}
    for component in components:
        match = re.match(r"([A-Za-z]+)", component["ref"])
        prefix = match.group(1) if match else "U"
        reference_counts[prefix] = reference_counts.get(prefix, 0) + 1
        component["reference_prefix"] = prefix
        component["schematic_ref"] = (
            f"{prefix}{reference_counts[prefix]}"
        )

    for index, component in enumerate(components):
        ref = component["ref"]
        schematic_ref = component["schematic_ref"]
        stem = clean_ref(ref)
        symbol, half, top, body_width = make_symbol(component)
        header.append(symbol)
        symbols.append(symbol.replace(
            quote("gen:" + stem), quote(stem), 1
        ))

        cx = 38.1 + (index % columns) * gap_x
        cy = 38.1 + (index // columns) * gap_y
        symbol_instance = [
            f"\t(symbol (lib_id {quote('gen:' + stem)}) "
            f"(at {cx:g} {cy:g} 0) (unit 1) "
            "(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)",
            f'\t\t(uuid "{stable_uuid("symbol/" + ref)}")',
            f'\t\t(property "Reference" {quote(schematic_ref)} '
            f"(at {cx:g} {cy + top + PIN_PITCH * 2:g} 0) "
            "(effects (font (size 1.27 1.27))))",
            f'\t\t(property "PCB_REF" {quote(ref)} '
            f"(at {cx:g} {cy:g} 0) "
            "(effects (font (size 1.27 1.27)) (hide yes)))",
            f'\t\t(property "Value" {quote(component["value"])} '
            f"(at {cx:g} {cy + top + PIN_PITCH:g} 0) "
            "(effects (font (size 1.27 1.27))))",
            f'\t\t(property "Footprint" {quote(component["footprint"])} '
            f"(at {cx:g} {cy:g} 0) "
            "(effects (font (size 1.27 1.27)) (hide yes)))",
            f'\t\t(property "Datasheet" "~" (at {cx:g} {cy:g} 0) '
            "(effects (font (size 1.27 1.27)) (hide yes)))",
        ]

        for pin_index, (number, _net) in enumerate(component["pins"]):
            left = pin_index < half
            row = pin_index if left else pin_index - half
            side = -1 if left else 1
            x = cx + side * (body_width / 2 + PIN_PITCH * 2)
            y = cy - (top - PIN_PITCH * 3 - row * PIN_STEP)
            symbol_instance.append(
                f'\t\t(pin {quote(number)} '
                f'(uuid "{stable_uuid("pin/" + ref + "/" + number)}"))'
            )
            net = _net or ""
            if not net:
                labels.append(
                    f'\t(no_connect (at {x:g} {y:g}) '
                    f'(uuid "{stable_uuid("no-connect/" + ref + "/" + number)}"))'
                )
            else:
                labels.append(
                    f'\t(global_label {quote(net)} (shape bidirectional) '
                    f"(at {x:g} {y:g} {180 if left else 0}) "
                    "(fields_autoplaced yes) "
                    "(effects (font (size 1.0 1.0)) "
                    f"(justify {'right' if left else 'left'} bottom)) "
                    f'(uuid "{stable_uuid("label/" + ref + "/" + number)}"))'
                )

        symbol_instance.append(
            f'\t\t(instances (project "ecocell-ocean" '
            f'(path "/{sheet_uuid}" (reference {quote(schematic_ref)}) '
            "(unit 1))))"
        )
        symbol_instance.append("\t)")
        instances.append("\n".join(symbol_instance))

    footer = [
        "\t)",
        *instances,
        *labels,
        '\t(sheet_instances (path "/" (page "1")))',
        ")",
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "\n".join([*header, *footer]) + "\n",
        encoding="utf-8",
    )
    library_path = output.parent / "gen.kicad_sym"
    library_path.write_text(
        '(kicad_symbol_lib (version 20250114) '
        '(generator "gen_ocean_sch")\n'
        + "\n".join(symbols)
        + "\n)\n",
        encoding="utf-8",
    )
    (output.parent / "sym-lib-table").write_text(
        '(sym_lib_table (version 7)\n'
        '  (lib (name "gen") (type "KiCad") '
        '(uri "${KIPRJMOD}/gen.kicad_sym") (options "") '
        '(descr "Generated Ocean PCB connectivity symbols"))\n'
        ')\n',
        encoding="utf-8",
    )
    (output.parent / "fp-lib-table").write_text(
        '(fp_lib_table (version 7)\n'
        '  (lib (name "EcoCell") (type "KiCad") '
        '(uri "${KIPRJMOD}/EcoCell.pretty") (options "") '
        '(descr "EcoCell project footprints"))\n'
        ')\n',
        encoding="utf-8",
    )
    return len(components)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=Path, default=DEFAULT_BOARD)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    board = pcbnew.LoadBoard(str(args.board))
    if board is None:
        raise SystemExit(f"cannot load board: {args.board}")
    components = pin_map(board)
    count = render(components, args.output)
    print(f"wrote {args.output} from {args.board}: {count} components")


if __name__ == "__main__":
    main()
