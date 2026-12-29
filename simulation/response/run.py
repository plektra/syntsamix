#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Frequency response of one channel side from the input header to the post-fader node.

Small-signal AC model of the channel card's audio path with the VCA at unity, for the
SPEC section 5 target "filter bypassed: 20 Hz to 20 kHz within +-0.5 dB" (validator
finding MAJOR 1 of 2026-12-28). Path, with the schematic's references (L side):

  J1 -> receiver U1 (10k legs, 220p RFI caps, G = 1/2) -> coupling pair C5+C21 -> R5 3k9
  -> trim stage U2 (feedback R7 820 + RV1 0..100k, C7 across it) -> low-cut select U4
  (low-cut off) -> R15 100k -> coupling pair C101+C108 -> FAC
  FAC loads: R101 10k (ladder pre-amp, virtual earth), R601 10k (HPF summer, virtual earth)
  bypass:  FAC -> U108 -> POSTFILT
  ladder:  FAC -> (ladder taken as flat, gain 1) -> pair C107+C109 -> R112 100k -> POSTFILT
  POSTFILT: R121 100k; coupling pair C221+C235 -> R201 10k -> VCA (unity) -> R203 10k with
  C203 100p -> inverter R204 / R205 -> POSTFADE

Each back-to-back pair of two polarised capacitors is half of one capacitor's value.
The zener soft clip (R9, D1, D2) does not conduct at small signal and is left out. The
master card is not in the model. Op amps: one pole, NE5532 10 MHz, TL072 3 MHz.

It compares the values drawn until 2026-12-29 (10 uF pairs, C7 = 56 pF), the first
candidate (22 uF pairs, C7 = 22 pF) and the values drawn on 2026-12-29 (decision 249:
47 uF pairs where the load is 10k or less, C7 = 10 pF), with the electrolytics at nominal
and at -20 %, and with the trim pot at +20 %. The ladder's output pair C107+C109 works
into 100k and stays 10 uF.

Requires ngspice on PATH. Standard library only.

Usage:  python3 simulation/response/run.py      (writes results.txt beside it)
"""

import re
import subprocess
import tempfile
from pathlib import Path

FREQS = [20, 30, 40, 1000, 10000, 20000]
RON = 35          # DG413 on resistance at +-15 V, ohms (maximum)

OPAMPS = """
.subckt oa inp inn out gbw=10Meg
G1 0 n1 inp inn 1
R1 n1 0 1e5
C1 n1 0 {1/(6.2832*gbw)}
E1 out 0 n1 0 1
.ends
"""


def netlist(cpl, cfb, rv, mode):
    """cpl: one capacitor of a pair (F); cfb: trim feedback capacitor (F); rv: trim pot (ohm)."""
    half = cpl / 2
    if mode == "bypass":
        path = f"Rsw fac post {RON}"
    else:   # ladder flat at gain 1, then its own output pair and R112, post-amp as a buffer
        path = f"""Elad iv 0 fac 0 1
Cpa iv pa 5u
R112 pa 0 100k
Epa post 0 pa 0 1"""
    cmds = "\n".join(f"ac lin 1 {f} {f}\nprint vdb(postfade) vdb(post)" for f in FREQS)
    return f"""* channel response
{OPAMPS}
Vin inp 0 dc 0 ac 2
* receiver, G = 1/2, inverting (IN- leg grounded at the source)
R1 inp a 10k
C1 a 0 220p
R19 a rxn 10k
R20 rxn rx 10k
R2 0 b 10k
C2 b 0 220p
R21 b rxp 10k
R22 rxp 0 10k
X1 rxp rxn rx oa gbw=3Meg
* trim stage
Cc1 rx s0 {half}
R5 s0 s 3.9k
X2 0 s trim oa
R7 s rvn 820
Rv rvn trim {rv + 1e-3}
C7 s trim {cfb}
* low-cut off: trim through the DG413 to PREFILT
Rsw1 trim pre {RON}
R15 pre 0 100k
Cc2 pre fac {half}
R101 fac 0 10k
R601 fac 0 10k
{path}
R121 post 0 100k
Cc3 post vin {half}
R201 vin iin 10k
X3 0 iin vo oa
R203 iin vo 10k
C203 iin vo 100p
R204 vo inv 10k
X4 0 inv postfade oa
R205 inv postfade 10k
.control
{cmds}
.endc
.end
"""


def run(cpl, cfb, rv, mode):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "c.cir"
        f.write_text(netlist(cpl, cfb, rv, mode))
        out = subprocess.run(["ngspice", "-b", str(f)], capture_output=True, text=True).stdout
    fade = [float(x) for x in re.findall(r"vdb\(postfade\) = ([-+0-9.eE]+)", out)]
    post = [float(x) for x in re.findall(r"vdb\(post\) = ([-+0-9.eE]+)", out)]
    assert len(fade) == len(FREQS) == len(post), out[-2000:]
    ref = FREQS.index(1000)
    return [x - fade[ref] for x in fade], [x - post[ref] for x in post], fade[ref]


def main():
    lines = ["Channel response, input header to POSTFADE, dB relative to 1 kHz (VCA at unity, low-cut off)",
             "POSTFILT column: the pre-fader node (PFL, meter, direct output, pre-fader AUX)", ""]
    head = f"{'values':<22}{'caps':<9}{'mode':<8}{'trim':<10}{'gain dB':>8}" + "".join(f"{f:>9}" for f in FREQS if f != 1000) + f"{'POSTFILT 20 Hz':>16}"
    worst = {}
    for name, cpl, cfb in (("10u pairs, C7 56p", 10e-6, 56e-12), ("22u pairs, C7 22p", 22e-6, 22e-12), ("47u pairs, C7 10p", 47e-6, 10e-12)):
        lines += [head]
        for tol, k in (("nominal", 1.0), ("-20 %", 0.8)):
            for mode in ("bypass", "ladder"):
                for tname, rv in (("minimum", 0), ("50k", 50e3), ("maximum", 100e3), ("max +20 %", 120e3)):
                    fade, post, g = run(cpl * k, cfb, rv, mode)
                    vals = [v for f, v in zip(FREQS, fade) if f != 1000]
                    lines.append(f"{name:<22}{tol:<9}{mode:<8}{tname:<10}{g:>8.2f}" + "".join(f"{v:>9.2f}" for v in vals) + f"{post[0]:>16.2f}")
                    if mode == "bypass":
                        worst.setdefault((name, tol), []).append(min(vals))
        lines.append("")
    lines.append("Largest deviation with the filter bypassed, 20 Hz to 20 kHz, any trim setting:")
    for (name, tol), v in worst.items():
        lines.append(f"  {name}, capacitors {tol}: {min(v):.2f} dB")
    text = "\n".join(lines) + "\n"
    (Path(__file__).parent / "results.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
