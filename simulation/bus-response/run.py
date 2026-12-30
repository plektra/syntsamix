#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Master bus summers: 20 kHz loss and stability against the feedback capacitor (ngspice).

Circuit (master Bus sheet, `hardware/master/scripts/bus_build.py`): op amp, R111-R121 22 kOhm with C121-C131
across it, bus resistors of 22 kOhm + 200 Ohm into the summing node, and the bus capacitance to AGND.

Op amps: two poles, the gain-bandwidth pole and a second pole AT the gain-bandwidth frequency, a deliberately
pessimistic guess (51 degrees of margin left at unity gain); no datasheet gives it. NE5532 10 MHz, TL072 3 MHz
(SC bus only). The bus capacitance is not measured: it is swept from 0.1 to 3 nF. The lightest resistive load
(no channel assigned, the CD4052B switches open) is taken as 1 GOhm, the heaviest as 19 inputs.

Loop gain is read with the loop opened at the op amp's input; overshoot with a 10 mV output step.
"""
import math, os, re, subprocess, tempfile

RF, RIN = 22e3, 22.2e3
AMPS = (("NE5532", 10e6), ("TL072", 3e6))
CFS = (100, 47, 33, 22)
CBS = (0.1e-9, 0.3e-9, 1e-9, 3e-9)
LOADS = ((0, 1e9), (19, RIN / 19))


def opamp(gbw):
    a0 = 1e5
    r1 = a0 / (2 * math.pi * gbw * 1e-9)
    r2 = 1 / (2 * math.pi * gbw * 1e-12)
    return f""".subckt opamp inp inn out
G1 0 a inp inn {a0 / r1}
R1 a 0 {r1}
C1 a 0 1n
E1 b 0 a 0 1
R2 b c {r2}
C2 c 0 1p
E2 d 0 c 0 1
Ro d out 1
.ends
"""


def spice(body, control):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.cir")
        with open(p, "w") as f:
            f.write("* bus summer\n" + body + ".control\nset noaskquit\n" + control + "quit\n.endc\n.end\n")
        out = subprocess.run(["ngspice", "-b", p], capture_output=True, text=True).stdout
    return {m[0]: float(m[1]) for m in re.findall(r"^(\w+)\s*=\s*([-+0-9.eE]+)", out, re.M)}


def margin(gbw, cf, cb, rs):
    body = opamp(gbw) + f"""V1 t 0 dc 0 ac 1
X1 0 t o opamp
Rf o fb {RF}
Cf o fb {cf}p
Rs fb 0 {rs}
Cb fb 0 {cb}
"""
    r = spice(body, """ac dec 400 100 100meg
let mag = vdb(fb)
let ph = 180/pi*cph(-v(fb))
meas ac fc when mag=0 fall=1
meas ac phx find ph when mag=0 fall=1
""")
    return r["fc"], 180 + r["phx"] if r["phx"] < 0 else r["phx"] - 180


def overshoot(gbw, cf, cb, rs):
    body = opamp(gbw) + f"""V1 in 0 pwl(0 0 1u 0 1.01u -10m)
Rin in fb {RF}
X1 0 fb o opamp
Rf o fb {RF}
Cf o fb {cf}p
Rs fb 0 {rs}
Cb fb 0 {cb}
"""
    r = spice(body, "tran 5n 60u 0 5n\nmeas tran vmax max v(o)\nmeas tran vend find v(o) at=59u\n")
    return 100 * (r["vmax"] / r["vend"] - 1)


def loss(gbw, cf, cb, rs):
    body = opamp(gbw) + f"""V1 in 0 dc 0 ac 1
Rin in fb {RF}
X1 0 fb o opamp
Rf o fb {RF}
Cf o fb {cf}p
Rs fb 0 {rs}
Cb fb 0 {cb}
"""
    r = spice(body, "ac dec 100 100 10meg\nlet g=vdb(o)\nmeas ac g1 find g at=1k\nmeas ac g20 find g at=20k\n")
    return r["g20"] - r["g1"]


def main():
    print("Master bus summer, 22 kOhm feedback; op amp second pole at its gain-bandwidth frequency (pessimistic)")
    for amp, gbw in AMPS:
        print(f"\n{amp}")
        print("Cf pF  inputs  bus nF  20 kHz dB  loop fc kHz  phase margin  overshoot")
        for cf in CFS:
            for n, rs in LOADS:
                for cb in CBS:
                    fc, pm = margin(gbw, cf, cb, rs)
                    print(f"{cf:5d} {n:7d} {cb * 1e9:7.1f} {loss(gbw, cf, cb, rs):10.2f} {fc / 1e3:12.0f} {pm:10.0f} deg {overshoot(gbw, cf, cb, rs):8.0f} %")


if __name__ == "__main__":
    main()
