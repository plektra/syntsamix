# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Independent reference netlists of the two input module boards, checked pin by pin.

Exports each board's netlist with kicad-cli and compares it with the tables below, which are
written from docs/INPUT-MODULE.md (header pinout, decision 181; mono normalling, decision 21;
direct outputs, decision 241), not from the drawings. Every pin of every part is listed, so a
missing, extra or moved pin fails. Then checks that the two headers agree pin for pin on the
nets the cable carries to both boards (the cable is 1:1 with three sockets).

Run from anywhere:  python3 check_netlists.py     (exit code 1 on any difference)
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.dirname(HERE)
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
NC = None  # pin deliberately unconnected

HEADER = {1: "DO_L", 2: "AGND", 3: "L+", 4: "L-", 5: "AGND", 6: "AGND", 7: "AGND", 8: "AGND",
          9: "R+", 10: "R-", 11: "AGND", 12: "DO_R"}

# Input board: J1 L/MONO IN, J2 R IN, J3 header. Tip hot, ring cold, sleeve AGND.
# J2's switch contacts (TN, RN) carry L+ and L-: with no plug in R IN they rest on its tip and
# ring, so R follows L (mono). J1's switch contacts and both sleeve switches are unused.
INPUT = {
    "J1": {"T": "L+", "R": "L-", "S": "AGND", "TN": NC, "RN": NC, "SN": NC},
    "J2": {"T": "R+", "R": "R-", "S": "AGND", "TN": "L+", "RN": "L-", "SN": NC},
    # DO_L and DO_R only pass this board on the cable
    "J3": {str(p): (NC if p in (1, 12) else n) for p, n in HEADER.items()},
}

# Output board: J4 OUT L, J5 OUT R, J6 header, R1/R2 ring to AGND.
OUTPUT = {
    "J4": {"T": "DO_L", "R": "RING_L", "S": "AGND", "TN": NC, "RN": NC, "SN": NC},
    "J5": {"T": "DO_R", "R": "RING_R", "S": "AGND", "TN": NC, "RN": NC, "SN": NC},
    "R1": {"1": "RING_L", "2": "AGND"},
    "R2": {"1": "RING_R", "2": "AGND"},
    # the input pairs end open on this board
    "J6": {str(p): (NC if p in (3, 4, 9, 10) else n) for p, n in HEADER.items()},
}
LOCAL = ("RING_L", "RING_R")  # nets with no name in the drawing: matched by their pin set


def export(sch):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "n.net")
        r = subprocess.run([CLI, "sch", "export", "netlist", "-o", out, sch], capture_output=True, text=True)
        if r.returncode or not os.path.exists(out):
            sys.exit(f"kicad-cli failed on {sch}: {r.stdout}{r.stderr}")
        text = open(out, encoding="utf-8").read()
    comps = set(re.findall(r'\(comp\s*\(ref "([^"]+)"\)', text))
    pins = {}
    for net in re.split(r'\(net\s*\(code', text)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', net).group(1)
        for ref, pin in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', net):
            pins[(ref, pin)] = name
    return comps, pins


def check(title, sch, ref):
    comps, pins = export(os.path.join(BOARD, sch))
    errs = []
    if comps != set(ref):
        errs.append(f"parts differ: drawn {sorted(comps)}, reference {sorted(ref)}")
    want = {(r, p): n for r, d in ref.items() for p, n in d.items()}
    # group drawn pins by net; a single-pin net is an unconnected pin
    by_net = {}
    for k, n in pins.items():
        by_net.setdefault(n, set()).add(k)
    drawn = {k: (n if len(by_net[n]) > 1 else NC) for k, n in pins.items()}
    for k in want:
        drawn.setdefault(k, NC)
    for k in sorted(set(drawn) - set(want)):
        errs.append(f"{k[0]}.{k[1]}: drawn but not in the reference")
    # reference nets as pin sets, compared with the drawn pin sets
    ref_sets = {}
    for k, n in want.items():
        if n is not NC:
            ref_sets.setdefault(n, set()).add(k)
    drawn_sets = {}
    for k, n in drawn.items():
        if n is not NC:
            drawn_sets.setdefault(n, set()).add(k)
    for n, s in sorted(ref_sets.items()):
        match = [dn for dn, ds in drawn_sets.items() if ds == s]
        if not match:
            errs.append(f"net {n}: reference {sorted(s)} has no equal drawn net")
        elif n not in LOCAL and match[0].lstrip("/") != n:
            errs.append(f"net {n}: drawn under the name {match[0]}")
    for k, n in sorted(want.items()):
        if n is NC and drawn[k] is not NC:
            errs.append(f"{k[0]}.{k[1]}: should be unconnected, drawn on {drawn[k]}")
    npins = len(want)
    print(f"{title}: {len(ref)} parts, {npins} pins, {len(ref_sets)} nets checked: "
          + ("OK" if not errs else f"{len(errs)} difference(s)"))
    for e in errs:
        print("  ", e)
    return not errs


def cable():
    """Every net the output board takes from the cable sits on the same pin number of both headers' contract."""
    bad = [p for p, n in OUTPUT["J6"].items() if n is not NC and HEADER[int(p)] != n]
    bad += [p for p, n in INPUT["J3"].items() if n is not NC and HEADER[int(p)] != n]
    print("cable 1:1 against docs/INPUT-MODULE.md:", "OK" if not bad else f"pins {bad} differ")
    return not bad


if __name__ == "__main__":
    ok = check("input board", "input-module-6p3.kicad_sch", INPUT)
    ok = check("output board", "output-board-6p3.kicad_sch", OUTPUT) and ok
    ok = cable() and ok
    sys.exit(0 if ok else 1)
