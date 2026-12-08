# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Fit trial for the channel HPF study [proposed]: does the card still place with the high-pass parts added?

Runs floorplan.py's placer (--twosided, decision 194) on the card's netlist plus the parts of the HPF circuit of
simulation/filter/hpf.py, which are not in the schematic. Nothing is written: it prints the placer's report.

Added (73 parts): three SSI2162 (integrators 1, integrators 2, damping; L and R in each chip), four TL072, one
DG413 (LPF / HPF select ahead of the bypass switch), the HPF button (a latching GPBS850L like the others, the
user 2026-12-08) with its LED, four 15 nF and six 2.2 nF capacitors, 33 resistors, four 10 uF cans (output
coupling) and 16 decoupling capacitors. HPF and BYPASS sit one behind the other at trial positions in the
RESONANCE row (three controls do not fit side by side there).

Usage (KiCad's Python):  <KiCad python> hpf_trial.py [--base] [--under]
  --base   the card as it is (the comparison)
  --under  the new chips on the underside
"""
import sys

BASE = "--base" in sys.argv
UNDER = "--under" in sys.argv
sys.argv = [sys.argv[0], "--twosided"]
import floorplan as fp   # noqa: E402  (reads the netlist on import)

R0805, C0805 = "Resistor_SMD:R_0805_2012Metric", "Capacitor_SMD:C_0805_2012Metric"
N0 = len(fp.FPID)


def add(ref, fpid, value, pins):
    fp.FPID[ref] = fpid; fp.SHEET[ref] = "Filter"; fp.VALUE[ref] = value
    for pin, net in pins.items():
        fp.PIN_NET[ref][pin] = net; fp.NET_PINS[net].append((ref, pin))


def two(ref, fpid, value, a, b):
    add(ref, fpid, value, {"1": a, "2": b})


def hpf():
    so8, ssop, so16 = ("Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "Package_SO:SSOP-10_3.9x4.9mm_P1.00mm",
                       "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm")
    pw8 = {"8": "+15V", "4": "-15V"}
    # TL072: A = pins 2 (-), 3 (+), 1 (out); B = 6, 5, 7
    add("U601", so8, "TL072", {**pw8, "2": "L_HS1", "3": "AGND", "1": "L_HPN", "6": "L_HS4", "5": "AGND", "7": "L_HP"})
    add("U602", so8, "TL072", {**pw8, "2": "L_HB1", "3": "AGND", "1": "L_HBP", "6": "L_HB2", "5": "AGND", "7": "L_HLP"})
    add("U603", so8, "TL072", {**pw8, "2": "R_HS1", "3": "AGND", "1": "R_HPN", "6": "R_HS4", "5": "AGND", "7": "R_HP"})
    add("U604", so8, "TL072", {**pw8, "2": "R_HB1", "3": "AGND", "1": "R_HBP", "6": "R_HB2", "5": "AGND", "7": "R_HLP"})
    # SSI2162 (as U201): 2 in, 3 control, 4 out; 9 in, 8 control, 7 out; 10 V+, 6 V-, 5 ground
    pw = {"10": "+15V", "6": "-15V", "5": "AGND"}
    add("U611", ssop, "SSI2162", {**pw, "2": "L_HA1", "3": "HVCF", "4": "L_HB1", "9": "R_HA1", "8": "HVCF", "7": "R_HB1"})
    add("U612", ssop, "SSI2162", {**pw, "2": "L_HA2", "3": "HVCF", "4": "L_HB2", "9": "R_HA2", "8": "HVCF", "7": "R_HB2"})
    add("U613", ssop, "SSI2162", {**pw, "2": "L_HAQ", "3": "HVCQ", "4": "L_HB2", "9": "R_HAQ", "8": "HVCQ", "7": "R_HB2"})
    # DG413 (as U108): switches (in, D, S) = (1, 2, 3), (16, 15, 14), (8, 7, 6), (9, 10, 11)
    add("U620", so16, "DG413DY", {"4": "-15V", "5": "AGND", "12": "+5V", "13": "+15V",
                                  "1": "MODE_A", "2": "L_FSEL", "3": "L_FILT", "16": "MODE_A", "15": "L_FSEL", "14": "L_HPO",
                                  "8": "MODE_A", "7": "R_FSEL", "6": "R_FILT", "9": "MODE_A", "10": "R_FSEL", "11": "R_HPO"})
    n = 601
    for P in "LR":
        r = []
        for a, b in ((f"{P}_FAC", "HS1"), ("HLP", "HS1"), ("HS1", "HPN"), ("HPN", "HA1"), ("HA1", "HC1"), ("HPN", "HS4"),
                     ("HS4", "HP"), ("HBP", "HA2"), ("HA2", "HC2"), ("HP", "HAQ"), ("HAQ", "HCQ"), ("HPO", "AGND")):
            a, b = (x if x.startswith(P) or x == "AGND" else f"{P}_{x}" for x in (a, b))
            two(f"R{n + len(r)}", R0805, "10k", a, b); r.append(1)
        for i, (a, b, v) in enumerate((("HC1", "AGND", "2n2"), ("HC2", "AGND", "2n2"), ("HCQ", "AGND", "2n2"),
                                       ("HB1", "HBP", "15n"), ("HB2", "HLP", "15n"))):
            two(f"C{n + i}", C0805, v, f"{P}_{a}", b if b == "AGND" else f"{P}_{b}")
        add(f"C{n + 10}", "Capacitor_SMD:CP_Elec_5x5.4", "10u 35V", {"1": f"{P}_HP", "2": f"{P}_HPM"})
        add(f"C{n + 11}", "Capacitor_SMD:CP_Elec_5x5.4", "10u 35V", {"1": f"{P}_HPO", "2": f"{P}_HPM"})
        n += 20
    # controls: cutoff divider, damping control network, HPF button logic
    for i, (a, b) in enumerate((("FCV", "HVCF"), ("HVCF", "AGND"), ("FCV", "HVCQ"), ("HVCQ", "AGND"), ("QW", "HVCQ"),
                                ("+15V", "HVCQ"), ("PGND", "MODE"), ("MODE", "MODE_A"))):
        two(f"R{661 + i}", R0805, "ctl", a, b)
    add("SW601", fp.FPID["SW181"], "MODE", {"2": "+5V", "3": "MODE"})
    k = 671
    for ic in ("U601", "U602", "U603", "U604", "U611", "U612", "U613", "U620"):
        two(f"C{k}", C0805, "100n", "+15V", "AGND"); two(f"C{k + 1}", C0805, "100n", "-15V", "AGND"); k += 2
    # the HPF button's LED and its resistor, as at the other buttons
    add("D601", fp.FPID["D183"], "HPF LED", {"1": "MODE_LEDK", "2": "MODE_LED"})
    two("R669", R0805, "12k", "+15V", "MODE_LED")
    fp.PIN_NET["SW601"].update({"5": "PGND", "6": "MODE_LEDK"})
    fp.NET_PINS["PGND"].append(("SW601", "5")); fp.NET_PINS["MODE_LEDK"].append(("SW601", "6"))
    fp.BUTTON_LED["SW601"] = "D601"
    # HPF and BYPASS buttons one behind the other at the right of RESONANCE, clear of the audio header underneath (ends at d 205.4)
    fp.FIX["SW601"] = (209.5, fp.CEN + 8, 0, "F", "origin")
    fp.FIX["SW181"] = (220.5, fp.CEN + 8, 0, "F", "origin")
    side = "B" if UNDER else "F"
    fp.IC.update({"U601": (214, 6, side), "U602": (214, 16, side), "U603": (204, 6, side), "U604": (204, 16, side),
                  "U611": (228, 16.5, side), "U612": (240, 16.5, side), "U613": (252, 8, side), "U620": (196, 24, side)})


if not BASE:
    hpf()
failed, band = fp.run()
top = fp.GRID["F"].used()
tot, worst = fp.hpwl()
print(f"{'card as it is' if BASE else 'card + HPF' + (' (new chips underneath)' if UNDER else '')}: "
      f"{len(fp.FPID)} parts ({len(fp.FPID) - N0:+d}), placed {len(fp.PL)}, not placed: {failed or 'none'}")
print(f"top side used {top:.0f} of {fp.W * fp.L:.0f} mm2 ({100 * top / (fp.W * fp.L):.0f} %); "
      f"underside used {fp.GRID['B'].used():.0f} mm2 (with keep-outs)")
print(f"signal net half-perimeter total {tot:.0f} mm")
far = sorted(((v, r) for r, v in fp.MOVED.items()), reverse=True)[:12]
print("pushed furthest from target:", ", ".join(f"{r} {v:.0f}" for v, r in far))
print("cans underneath:", sorted(r for r, v in fp.PL.items() if v[3] == "B" and fp.is_can(r)) or "none")
if not BASE:
    new = [r for r in fp.PL if r[1:].isdigit() and 600 <= int(r[1:]) < 700]
    ds = [fp.PL[r][0] for r in new]
    print(f"HPF parts lie between d {min(ds):.0f} and d {max(ds):.0f} mm; "
          f"underneath: {sum(fp.PL[r][3] == 'B' for r in new)} of {len(new)}")
    print("HPF chips:", ", ".join(f"{r} d {fp.PL[r][0]:.0f} u {fp.PL[r][1]:.0f} {fp.PL[r][3]}" for r in sorted(new) if r[0] == "U"))
