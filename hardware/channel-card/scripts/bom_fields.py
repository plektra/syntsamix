# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Fill the empty BOM fields (Manufacturer, MPN, Supplier, SupplierPN) of the card's symbols and of its board file's
footprints from docs/parts.csv, by ProjectPN. Plain Python, KiCad closed:
  bom_fields.py [--check]
Run it after a sheet rebuild (post_wired.py, fix_paths.py) and before the netlist check: rebuild_all.sh does. A field
that already has a value is never changed: where it differs from parts.csv the script prints it. Fields that parts.csv
does not have either are listed as open. Resistors and capacitors are left as drawn (decision 122: their source is
recorded when the BOM is fixed; ProjectPN joins them to parts.csv). --check writes nothing."""
import collections, csv, glob, os, re, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
CARD = os.path.dirname(HERE)
NAME = os.path.basename(CARD)
FIELDS = ("Manufacturer", "MPN", "Supplier", "SupplierPN")
check = "--check" in sys.argv
parts = {r["ProjectPN"]: r for r in csv.DictReader(open(os.path.join(CARD, "..", "..", "docs", "parts.csv"), encoding="utf-8"))}
PROP = re.compile(r'\n\t\t\(property "([^"]+)" "([^"]*)"\n.*?\n\t\t\)', re.S)
filled, differ, open_ = collections.Counter(), set(), collections.defaultdict(set)


def block(m, k0):
    k = m[0]
    props = {p[1]: p for p in PROP.finditer(k)}
    pn = props["ProjectPN"][2] if "ProjectPN" in props else ""
    ref = props["Reference"][2] if "Reference" in props else ""
    if not pn.startswith("SX-") or pn.startswith(("SX-R-", "SX-C-")) or ref.startswith("#"):
        return k
    row = parts.get(pn)
    if not row:
        differ.add((pn, "no row in parts.csv", ref)); return k
    for f in FIELDS:
        have, want = props[f][2] if f in props else "", row[f]
        if have and want and have != want:
            differ.add((pn, f, f"{have} on the {k0}, {want} in parts.csv"))
        elif not have and not want:
            open_[(pn, f)].add(ref)
        elif not have:
            assert '"' not in want and "\\" not in want
            if f in props:
                k = k.replace(f'(property "{f}" ""', f'(property "{f}" "{want}"', 1)
            else:   # a copy of the ProjectPN field, after the last BOM field that is there
                new = props["ProjectPN"][0].replace(f'"ProjectPN" "{pn}"', f'"{f}" "{want}"', 1)
                new = re.sub(r'\(uuid "[^"]+"\)', lambda _: f'(uuid "{uuid.uuid4()}")', new)
                last = [p for p in PROP.finditer(k) if p[1] in ("ProjectPN",) + FIELDS][-1]
                k = k[:last.end()] + new + k[last.end():]
            filled[k0] += 1
    return k


for path in sorted(glob.glob(os.path.join(CARD, "*.kicad_sch"))) + [os.path.join(CARD, NAME + ".kicad_pcb")]:
    if not os.path.exists(path):
        continue
    sch = path.endswith("_sch")
    old = open(path, encoding="utf-8").read()
    new = re.sub(r'\n\t\(%s\b.*?\n\t\)' % ("symbol" if sch else "footprint"), lambda m: block(m, "sheet" if sch else "board"), old, flags=re.S)
    if new != old and not check:
        open(path, "w", encoding="utf-8").write(new)
print(f"BOM fields {'missing' if check else 'filled'}: {filled['sheet']} on the sheets, {filled['board']} on the board")
for d in sorted(differ):
    print("differs:", *d)
for (pn, f), refs in sorted(open_.items()):
    print("open in parts.csv too:", pn, f, ", ".join(sorted(refs)))
