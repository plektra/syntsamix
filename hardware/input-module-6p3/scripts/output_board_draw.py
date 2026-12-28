# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Draw the output board's schematic (direct output jacks, decisions 241, 242).

Writes ../output-board-6p3.kicad_sch: two NYS216 jacks (OUT L, OUT R), one 100 Ohm resistor
from each ring to AGND (impedance-balanced like the AUX sends) and the 2x6 box header that
takes the third socket of the input cable. The library symbols are copied from the committed
schematics (jack and header from the input board, Device:R from the channel card), so the
drawing uses exactly the symbols already in the project. Rebuilding replaces the whole file.
The independent reference netlist is in check_netlists.py: run it after this script.

Run from anywhere:  python3 output_board_draw.py
"""
import os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.dirname(HERE)
OUT = os.path.join(BOARD, "output-board-6p3.kicad_sch")
PROJECT = "output-board-6p3"
NS = uuid.UUID("c0ffee00-0000-4000-8000-0000000062d3")
ROOT = str(uuid.uuid5(NS, "root"))
_n = [0]


def uid(tag=""):
    _n[0] += 1
    return str(uuid.uuid5(NS, f"{tag}{_n[0]}"))


def lib_symbol(path, name):
    """Return the balanced (symbol "<name>" ...) block of a schematic's lib_symbols."""
    text = open(path, encoding="utf-8").read()
    start = text.index(f'(symbol "{name}"')
    depth, i, in_str = 0, start, False
    while True:
        ch = text[i]
        if in_str:
            if ch == "\\":
                i += 1
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
        i += 1


def prop(name, value, x, y, hide=True, justify="", angle=0):
    j = f" (justify {justify})" if justify else ""
    h = " (hide yes)" if hide else ""
    return (f'\t\t(property "{name}" "{value}"\n\t\t\t(at {x} {y} {angle})\n'
            f'\t\t\t(effects (font (size 1.27 1.27)){j}{h})\n\t\t)\n')


def symbol(lib_id, ref, value, x, y, rot, footprint, fields, ref_at, val_at, pins):
    s = (f'\t(symbol\n\t\t(lib_id "{lib_id}")\n\t\t(at {x} {y} {rot})\n\t\t(unit 1)\n'
         f'\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n'
         f'\t\t(uuid "{uid(ref)}")\n')
    # a field of a symbol turned 90 degrees needs angle 90 to read horizontally
    s += prop("Reference", ref, *ref_at, hide=False, angle=rot)
    s += prop("Value", value, *val_at, hide=False, angle=rot)
    s += prop("Footprint", footprint, x, y)
    s += prop("Datasheet", "~", x, y)
    for k, v in fields:
        s += prop(k, v, x, y)
    for p in pins:
        s += f'\t\t(pin "{p}" (uuid "{uid(ref + p)}"))\n'
    s += (f'\t\t(instances\n\t\t\t(project "{PROJECT}"\n\t\t\t\t(path "/{ROOT}"\n'
          f'\t\t\t\t\t(reference "{ref}") (unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n')
    return s


def label(name, x, y, left):
    """Global label; left=True puts the text to the left of the point (wire comes from the right)."""
    rot, just = (180, "right") if left else (0, "left")
    return (f'\t(global_label "{name}"\n\t\t(shape bidirectional)\n\t\t(at {x} {y} {rot})\n'
            f'\t\t(effects (font (size 1.524 1.524)) (justify {just}))\n\t\t(uuid "{uid(name)}")\n\t)\n')


def wire(x1, y1, x2, y2):
    return (f'\t(wire\n\t\t(pts (xy {x1} {y1}) (xy {x2} {y2}))\n\t\t(stroke (width 0) (type solid))\n'
            f'\t\t(uuid "{uid("w")}")\n\t)\n')


def nc(x, y):
    return f'\t(no_connect (at {x} {y}) (uuid "{uid("nc")}"))\n'


def text(t, x, y):
    return (f'\t(text "{t}"\n\t\t(exclude_from_sim no)\n\t\t(at {x} {y} 0)\n'
            f'\t\t(effects (font (size 1.27 1.27)) (justify left))\n\t\t(uuid "{uid("t")}")\n\t)\n')


JACK = [("ProjectPN", "SX-CONN-015"), ("Manufacturer", "Rean"), ("MPN", "NYS216"),
        ("Supplier", "Mouser"), ("SupplierPN", "568-NYS216")]
RES = [("ProjectPN", "SX-R-124"), ("Manufacturer", "YAGEO"), ("MPN", "MFR-25FBF52-100R"),
       ("Supplier", "Mouser"), ("SupplierPN", "603-MFR-25FBF52-100R")]
HDR = [("ProjectPN", "SX-CONN-024"), ("Manufacturer", "Adam Tech"), ("MPN", "BHR-12-VUA"),
       ("Supplier", "Mouser"), ("SupplierPN", "737-BHR-12-VUA")]
JACK_FP = "syntsamix:Jack_6.35mm_Rean_NYS216_Horizontal"
RES_FP = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
HDR_FP = "Connector_IDC:IDC-Header_2x06_P2.54mm_Vertical"


def jack(ref, value, rref, net, y):
    """Jack at (50.8, y): sleeve y-5.08, ring y, tip y+5.08 on x 55.88; the switch contacts are unused."""
    x = 55.88
    s = symbol("Connector_Audio:AudioJack3_Switch", ref, value, 50.8, y, 0, JACK_FP, JACK,
               (40.64, y - 11.43), (40.64, y - 8.89), ["R", "RN", "S", "SN", "T", "TN"])
    s += wire(x, y - 5.08, 60.96, y - 5.08) + label("AGND", 60.96, y - 5.08, False)
    s += nc(x, y - 2.54) + nc(x, y + 2.54) + nc(x, y + 7.62)
    # ring through 100 Ohm to AGND: resistor lying on the ring line, pin 1 towards the jack
    s += wire(x, y, 67.31, y)
    s += symbol("Device:R", rref, "100", 71.12, y, 90, RES_FP, RES,
                (71.12, y - 2.54), (71.12, y + 2.54), ["1", "2"])
    s += wire(74.93, y, 81.28, y) + label("AGND", 81.28, y, False)
    s += wire(x, y + 5.08, 60.96, y + 5.08) + label(net, 60.96, y + 5.08, False)
    return s


def header():
    """J6 at (152.4, 78.74): odd pins on the left (x 147.32), even on the right (x 160.02), 2.54 apart from y 73.66."""
    names = {1: "DO_L", 2: "AGND", 5: "AGND", 6: "AGND", 7: "AGND", 8: "AGND", 11: "AGND", 12: "DO_R"}
    s = symbol("Connector_Generic:Conn_02x06_Odd_Even", "J6", "INPUT CABLE, 3RD SOCKET", 152.4, 78.74, 0,
               HDR_FP, HDR, (153.67, 68.58), (153.67, 91.44), [str(i) for i in range(1, 13)])
    for pin in range(1, 13):
        y = round(73.66 + 2.54 * ((pin - 1) // 2), 2)
        left = pin % 2 == 1
        x = 147.32 if left else 160.02
        if pin in names:
            x2 = 142.24 if left else 165.1
            s += wire(min(x, x2), y, max(x, x2), y) + label(names[pin], x2, y, left)
        else:
            s += nc(x, y)  # L+, L-, R+, R-: the cable's input conductors end open here
    return s


def main():
    inp = os.path.join(BOARD, "input-module-6p3.kicad_sch")
    chan = os.path.join(BOARD, "..", "channel-card", "chain.kicad_sch")
    libs = [lib_symbol(inp, "Connector_Generic:Conn_02x06_Odd_Even"),
            lib_symbol(inp, "Connector_Audio:AudioJack3_Switch"),
            lib_symbol(chan, "Device:R")]
    s = (f'(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n'
         f'\t(uuid "{ROOT}")\n\t(paper "A4")\n\t(title_block\n'
         f'\t\t(title "Input module, 6.3 mm: output board (direct outputs)")\n\t\t(date "2026-12-28")\n'
         f'\t\t(rev "0.1")\n\t\t(company "Syntsamix")\n'
         f'\t\t(comment 1 "Passive board: header pinout in docs/INPUT-MODULE.md; third socket of the input cable")\n'
         f'\t\t(comment 2 "Impedance-balanced direct outputs: ring through 100 R to AGND (decision 241)")\n\t)\n'
         f'\t(lib_symbols\n\t' + "\n\t".join(libs) + '\n\t)\n')
    s += text("Direct outputs, pre-fader and post-filter (decision 241). Tip: signal through 100 R on the channel card.", 35.56, 40.64)
    s += text("Ring: 100 R to AGND here, so both legs show the same impedance (impedance-balanced, like the AUX sends).", 35.56, 43.18)
    s += text("Pins 3, 4, 9, 10 (L+, L-, R+, R-) are not used on this board.", 132.08, 60.96)
    s += jack("J4", "OUT L", "R1", "DO_L", 60.96)
    s += jack("J5", "OUT R", "R2", "DO_R", 96.52)
    s += header()
    s += '\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n)\n'
    open(OUT, "w", encoding="utf-8").write(s)
    print("wrote", os.path.relpath(OUT, BOARD))


if __name__ == "__main__":
    main()
