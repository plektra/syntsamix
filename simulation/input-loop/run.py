#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Loop from the direct output back into the input beside it on J1 (decision 261; calculated, no ngspice).

DO_L (pin 1) lies beside L+ (pin 3), DO_R (pin 12) beside R- (pin 10). The loop: stray capacitance from
DO to the input leg, receiver (10k legs, 220 pF, G = 1/2), trim stage at full trim, filter bypassed at
unity, pre-fader buffer. One-pole op amps (TL072 3 MHz, NE5532 10 MHz). The path from input to direct
output is non-inverting on the hot leg, so only positive real loop gain >= 1 oscillates."""
import math
from pathlib import Path

PI = math.pi
FS = [10 ** (2 + 5 * i / 5000) for i in range(5001)]
POT = 120e3                      # TRIM 100k at +20 %, the worst case
SOCKET, CABLE_3M = 30e-12, 300e-12   # capacitance to AGND: socket with TVS; 3 m cable at 100 pF/m [estimate]


def par(*z):
    return 1 / sum(1 / x for x in z)


def loop(f, cm, rs, leg, cg):
    s = 2j * PI * f
    a = lambda gbw: 2 * PI * gbw / s
    zc = 1 / (s * 220e-12)
    zin = 10e3 + par(zc, 10e3 if leg == "hot" else 20e3)
    v = 1 / (1 + (1 / (s * cm)) / par(zin, rs, 1 / (s * cg)))
    if leg == "hot":
        rx = -v / zin * zc / (zc + 10e3) * 10e3 / (1 + 2 / a(3e6))
    else:                        # the hot leg sees the same source resistance
        ng = 1 + 10e3 / (10e3 + par(zc, 10e3 + rs))
        rx = v * par(zc, 20e3) / zin / 2 * ng / (1 + ng / a(3e6))
    g = par(820 + POT, 1 / (s * 10e-12)) / 3900
    return rx * -g / (1 + (1 + g) / a(10e6)) / (1 + 1 / a(10e6))


def onset(rs, leg, cg):
    """Smallest coupling with a positive real loop gain of 1; bisected, since the coupling loads the node."""
    def bad(cm):
        l = [loop(f, cm, rs, leg, cg) for f in FS]
        return any(p.imag * q.imag < 0 and p.real >= 1 for p, q in zip(l, l[1:]))
    if not bad(1e-9):
        return None
    lo, hi = 0.0, 1e-9
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if bad(mid) else (mid, hi)
    return hi


CASES = (("nothing in this socket", 1e12, SOCKET), ("3 m cable, far end open", 1e12, CABLE_3M),
         ("source of 1 kohm", 1e3, SOCKET), ("empty, contacts to AGND (0.1 ohm)", 0.1, SOCKET))

out = ["Peak loop gain at full trim (pot +20 %), filter bypassed; coupling at which it oscillates", ""]
for name, rs, cg in CASES:
    for leg, pins in (("hot", "DO_L to L+"), ("cold", "DO_R to R-")):
        row = []
        for cm in (2e-12, 5e-12, 10e-12):
            m = max(abs(loop(f, cm, rs, leg, cg)) for f in FS)
            row.append(f"{cm*1e12:.0f} pF {20*math.log10(m):7.1f} dB")
        c = onset(rs, leg, cg)
        out.append(f"{name:35}{pins:12}" + "  ".join(row) + "  oscillates from " +
                   (f"{c*1e12:.0f} pF" if c else "over 1000 pF"))
text = "\n".join(out) + "\n"
print(text, end="")
(Path(__file__).parent / "results.txt").write_text(text)
