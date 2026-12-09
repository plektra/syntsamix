# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Floorplan trial for the channel HPF (decision 217; its circuit is still [proposed]): where does the block go?

Runs floorplan.py's placer (--twosided, decision 194) on the card's netlist plus the parts of the HPF circuit of
simulation/filter/hpf.py, which are not in the schematic yet, and prints the placer's report. It writes drawings
and positions to build/floorplan-hpf<plan>*.svg / .json (build/ is not in git), never the board or placement.csv.

Plans (where the eight new chips are seeded; the chip parts follow their nets, underneath as on the whole card):
  default  the block underneath in front of the filter, d 150 to 205, left of the audio header J501 and under the
           bypass switch U108: SMD parts may sit in the header band, 2 mm from the shrouds (decision 201)
  --far    the trial of 2026-12-08: the chips on top wherever room was left behind the filter (the comparison)
  --under  the 2026-12-08 anchors on the underside

The new parts hang on the card's real nets: the HPF input is the ladder's input /Filter/L_FAC, R_FAC (also on
U108's dry pins); the LPF / HPF select U620 sits between the ladder's output (U106, R113 / R163) and the bypass
switch U108's wet pins; the controls come from /Filter/FCV (cutoff) and /Filter/QW (the RESONANCE wiper).

Added (73 parts): three SSI2162 (integrators 1, integrators 2, damping; L and R in each chip), four TL072, one
DG413 (LPF / HPF select ahead of the bypass switch), the HPF button (a latching GPBS850L like the others, the
user 2026-12-08) with its LED, four 15 nF and six 2.2 nF capacitors, 33 resistors, four 10 uF cans (output
coupling) and 16 decoupling capacitors. HPF and BYPASS sit one behind the other at trial positions in the
RESONANCE row (three controls do not fit side by side there); the positions are a panel decision for /system.

Usage (KiCad's Python):  <KiCad python> hpf_trial.py [--base | --far | --under]
  --base   the card as it is (run it first: the other plans report against build/floorplan-hpf-base.json)
"""
import json, math, os, sys

BASE = "--base" in sys.argv
UNDER = "--under" in sys.argv
FAR = "--far" in sys.argv
PLAN = "-base" if BASE else "-under" if UNDER else "-far" if FAR else ""
sys.argv = [sys.argv[0], "--twosided"]
import floorplan as fp   # noqa: E402  (reads the netlist on import)

R0805, C0805 = "Resistor_SMD:R_0805_2012Metric", "Capacitor_SMD:C_0805_2012Metric"
N0 = len(fp.FPID)
# the study's net names on the card's netlist; the ladder's output is the post-gain stage behind R113 / R163
REAL = {"L_FAC": "/Filter/L_FAC", "R_FAC": "/Filter/R_FAC", "FCV": "/Filter/FCV", "QW": "/Filter/QW",
        "L_FILT": "Net-(R113-Pad2)", "R_FILT": "Net-(R163-Pad2)"}
for _n in REAL.values():
    assert _n in fp.NET_PINS, f"net {_n} is not in the netlist any more"
# default plan: underneath, in the order of the signal from the front to the filter end: summer and inverter op
# amps, the cells, the integrator op amps, the select switch under U108; (d, u, side) as floorplan.py's IC
# The ladder's coupling cans are back-to-back pairs (decision 161) and want the room the block and the two buttons
# take: the input pairs (C101 + C108, C151 + C158) go together to the low-cut switch U4's end of the long L_FAC /
# R_FAC run, the output pairs (C107 + C109, C157 + C159) between the I-V amplifier U105 and the post gain U106
LADDER_CANS = {"C151": (248, 4, "B"), "C158": (256, 18, "B"), "C101": (248, 4, "F"), "C108": (258, 8, "B"),
               "C157": (219, 10, "B"), "C159": (206, 16, "B"), "C107": (216, 16, "B"), "C109": (198, 5, "F")}
# the right channel's post-filter coupling pair lost C285's place under the header band to the block: both on the
# free top area over the power header, toward the pre-fader buffer U301 they feed
POST_CANS = {"C271": (152, 5, "F"), "C285": (152, 11, "F")}
PLAN_BAND = {**LADDER_CANS, **POST_CANS,
             "U620": (200, 6, "B"), "C611": (199, 16, "B"), "C612": (192, 16, "B"), "C631": (191, 6, "B"), "C632": (185, 6, "B"),
             "U601": (183, 16, "B"), "U603": (177, 7, "B"), "U613": (174, 16, "B"), "U611": (168, 7, "B"),
             "U612": (165, 16, "B"), "U602": (158, 15, "B"), "U604": (158, 8, "B")}
# buttons: 11.75 mm apart, so the HPF button's LED (5.9 mm behind the plunger) clears the BYPASS switch body
HPF_D, BYPASS_D = 209.5, 221.25


def add(ref, fpid, value, pins):
    fp.FPID[ref] = fpid; fp.SHEET[ref] = "Filter"; fp.VALUE[ref] = value
    for pin, net in pins.items():
        net = REAL.get(net, net)
        fp.PIN_NET[ref][pin] = net; fp.NET_PINS[net].append((ref, pin))


def two(ref, fpid, value, a, b):
    add(ref, fpid, value, {"1": a, "2": b})


def rewire(ref, pin, net):
    fp.NET_PINS[fp.PIN_NET[ref][pin]].remove((ref, pin)); fp.PIN_NET[ref][pin] = net; fp.NET_PINS[net].append((ref, pin))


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
    # the bypass switch takes its wet signal from the LPF / HPF select instead of the ladder's output
    assert fp.PIN_NET["U108"]["14"] == REAL["L_FILT"] and fp.PIN_NET["U108"]["11"] == REAL["R_FILT"]
    rewire("U108", "14", "L_FSEL"); rewire("U108", "11", "R_FSEL")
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
    fp.FIX["SW601"] = (HPF_D, fp.CEN + 8, 0, "F", "origin")
    fp.FIX["SW181"] = (BYPASS_D, fp.CEN + 8, 0, "F", "origin")
    # the control dividers at the cells' control pins, so the long FCV and QW runs carry the undivided voltage
    for r in ("R661", "R662"):
        fp.NEAR[r] = ("U611", "3")
    for r in ("R663", "R664", "R665", "R666"):
        fp.NEAR[r] = ("U613", "3")
    if FAR or UNDER:
        side = "B" if UNDER else "F"
        fp.IC.update({"U601": (214, 6, side), "U602": (214, 16, side), "U603": (204, 6, side), "U604": (204, 16, side),
                      "U611": (228, 16.5, side), "U612": (240, 16.5, side), "U613": (252, 8, side), "U620": (196, 24, side)})
    else:
        fp.IC_LATE.update(PLAN_BAND)


def box(refs):
    return (min(fp.BOX[r][0] for r in refs), max(fp.BOX[r][1] for r in refs),
            min(fp.BOX[r][2] for r in refs), max(fp.BOX[r][3] for r in refs))


def report_hpf():
    new = [r for r in fp.PL if r[1:].isdigit() and 600 <= int(r[1:]) < 700]
    chips = sorted(r for r in new if r[0] == "U")
    b = box(chips)
    print(f"HPF chips within d {b[0]:.0f} to {b[1]:.0f}, u {b[2]:.0f} to {b[3]:.0f}: "
          + ", ".join(f"{r} d {fp.PL[r][0]:.0f} u {fp.PL[r][1]:.0f} {fp.PL[r][3]}" for r in chips))
    b = box(new)
    print(f"all {len(new)} HPF parts within d {b[0]:.0f} to {b[1]:.0f}; underneath: {sum(fp.PL[r][3] == 'B' for r in new)}; "
          f"cans: " + ", ".join(f"{r} d {fp.PL[r][0]:.0f} u {fp.PL[r][1]:.0f} {fp.PL[r][3]}" for r in sorted(new) if fp.is_can(r)))
    hn = []     # the nets the HPF parts are on: half-perimeter
    for net, pins in fp.NET_PINS.items():
        if fp.signal(net) and any(r in new for r, _ in pins):
            pts = [fp.PAD[r][p] for r, p in pins if r in fp.PAD and p in fp.PAD[r]]
            if len(pts) > 1:
                hn.append((max(p[0] for p in pts) - min(p[0] for p in pts) + max(p[1] for p in pts) - min(p[1] for p in pts), net))
    hn.sort(reverse=True)
    print(f"HPF nets: {len(hn)}, half-perimeter total {sum(w for w, _ in hn):.0f} mm; longest: "
          + ", ".join(f"{n.split('/')[-1]} {w:.0f}" for w, n in hn[:8]))
    print("buttons: " + ", ".join(f"{n} {r} d {fp.FIX[r][0]:.1f} u {fp.FIX[r][1]:.1f}" for n, r in (("HPF", "SW601"), ("BYPASS", "SW181")))
          + f"; LEDs at d {fp.FIX['SW601'][0] + 5.9:.1f} and {fp.FIX['SW181'][0] + 5.9:.1f}")
    fixed = set(fp.FIX) | set(fp.BUTTON_LED.values())     # these are put without a check: check the moved ones here
    for r in ("SW601", "D601", "SW181", "D183"):
        a = fp.BOX[r]
        hit = [q for q in fixed if q != r and fp.PL[q][3] == "F" and a[0] < fp.BOX[q][1] - 1e-6 and fp.BOX[q][0] < a[1] - 1e-6
               and a[2] < fp.BOX[q][3] - 1e-6 and fp.BOX[q][2] < a[3] - 1e-6]
        if hit:
            print(f"conflict: {r} courtyard overlaps {', '.join(sorted(hit))}")
    bp = os.path.join(fp.BUILD, "floorplan-hpf-base.json")      # how far the card's own parts moved
    if os.path.exists(bp):
        old = json.load(open(bp))["placed"]
        mv = sorted(((math.hypot(fp.PL[r][0] - v[0], fp.PL[r][1] - v[1]) + (10 if fp.PL[r][3] != v[3] else 0), r)
                     for r, v in old.items()), reverse=True)
        front = sum(1 for m, r in mv if old[r][0] < 150 and m > 0.01)
        print(f"the card's own parts against --base: {sum(m > 0.01 for m, _ in mv)} of {len(mv)} moved ({front} of them in front of "
              f"d 150), {sum(m > 5 for m, _ in mv)} by more than 5 mm (a change of side counts 10); furthest: "
              + ", ".join(f"{r} {m:.0f}" for m, r in mv[:10]))
    else:
        print("(run --base first for the comparison with the card as it is)")


if not BASE:
    hpf()
failed, band = fp.run()
fp.TAG = "-hpf" + PLAN
os.makedirs(fp.BUILD, exist_ok=True)
fp.svg(band)
json.dump({"placed": fp.PL}, open(os.path.join(fp.BUILD, f"floorplan{fp.TAG}.json"), "w"), indent=0)
top = fp.GRID["F"].used()
tot, worst = fp.hpwl()
print(f"{'card as it is' if BASE else 'card + HPF, plan' + (PLAN.replace('-', ' ') or ' band')}: "
      f"{len(fp.FPID)} parts ({len(fp.FPID) - N0:+d}), placed {len(fp.PL)}, not placed: {failed or 'none'}")
print(f"top side used {top:.0f} of {fp.W * fp.L:.0f} mm2 ({100 * top / (fp.W * fp.L):.0f} %); "
      f"underside used {fp.GRID['B'].used():.0f} mm2 (with keep-outs)")
print(f"signal net half-perimeter total {tot:.0f} mm")
far = sorted(((v, r) for r, v in fp.MOVED.items()), reverse=True)[:12]
print("pushed furthest from target:", ", ".join(f"{r} {v:.0f}" for v, r in far))
print("cans underneath:", sorted(r for r, v in fp.PL.items() if v[3] == "B" and fp.is_can(r)) or "none")
off = sorted(((v, r) for r, v in fp.NEAR_DIST.items() if v > fp.NEAR_MAX), reverse=True)
print(f"layout rules: pad to anchor at most {max(fp.NEAR_DIST.values()):.1f} mm; over {fp.NEAR_MAX:.0f} mm: "
      + (", ".join(f"{r} {v:.1f}" for v, r in off) or "none"))
if not BASE:
    report_hpf()
