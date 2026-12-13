#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Beat LED on the cue bus (master card, Headphones sheet, decision 216).

One TL072. Half A sums CUE_L_SUM and CUE_R_SUM (22k each) and is an inverting
half-wave precision rectifier whose feedback (47k with 1 uF across it, 3.4 Hz) already
averages: gain 2.1, output negative-going. Two passive low-pass sections follow (47k / 1 uF,
220k / 220 nF: three poles near 3.3 Hz in all, so a single bass note leaves less ripple
than the hysteresis at any level), then 1 uF into 1 MOhm (0.16 Hz) removes the DC so the
detector does not depend on the cue level. Half B is a comparator with +-29 mV of
hysteresis (100k / 220 Ohm on the + input); its output drives an MMBT3904 through
100k / 22k, with 100 nF from collector to base (edges of 1 to 3 ms), which switches the
LED from +5 V (1k) to PGND. A second MMBT3904 shorts that base while PFL_ACT is high.

Each case plays two tones a small interval apart and counts the LED's flashes: the
count must equal the beat rate, with no short extra pulses (flicker). Uses the
TL072-like model of simulation/compressor.

Requires ngspice on PATH. Standard library only.

Usage:  python3 simulation/beat/run.py
"""

import math
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "compressor"))
from run import OPAMP, MODELS  # noqa: E402

DBU = 0.7746
HYST_R = 220          # R hysteresis divider bottom (ohms)
R_IN = 22e3           # R1, R2 from each cue side
R_F = 47e3            # rectifier feedback R3 (gain R_F / 47k per side)
C_INT = 1e-6          # across the rectifier feedback R3: first pole
R_LP1, C_LP1 = 47e3, 1e-6
R_LP2, C_LP2 = 220e3, 220e-9
C_HP, R_HP = 1e-6, 1e6


def pk(dbu):
    return DBU * math.sqrt(2) * 10 ** (dbu / 20)


def tone(a, f, saw=False):
    """Sine, or a sawtooth-like wave (8 harmonics at 1/k) of the same fundamental amplitude."""
    w = 2 * math.pi * f
    if not saw:
        return f"{a:.6g}*sin({w:.9g}*time)"
    return "+".join(f"{a / k:.6g}*sin({w * k:.9g}*time)" for k in range(1, 9))


def simulate(f1, f2, dbu1, dbu2=None, tstop=10.0, saw=False, sides=2, pfl=0.1, fullwave=False, step=None):
    """Returns (time, led current, band-passed envelope, comparator output) lists."""
    dbu2 = dbu1 if dbu2 is None else dbu2
    src = tone(pk(dbu1), f1, saw) + ("+" + tone(pk(dbu2), f2, saw) if f2 else "")
    step = step or min(100e-6, 1 / (40 * max(f1, f2 or 0) * (8 if saw else 1)))
    rside = f"R2 cue n {R_IN:g}" if sides == 2 else f"R2 0 n {R_IN:g}"
    if fullwave:   # alternative B: hw (negative half-wave) and the input summed, envelope negative-going
        rect = "R4a hw m 10k\nR4b cue m 20k\nX3 0 m fw opamp\nR4c fw m 20k\nR4 fw a {r}".format(r=R_LP1)
        rect = "E9 inv 0 fw 0 -1\n" + rect.replace("R4 fw a", "R4 inv a")
    else:
        rect = f"R4 hw a {R_LP1:g}"
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "o.txt"
        net = f"""* beat LED
Vcc vcc 0 15
V5 v5 0 5
Vpfl pfl 0 {pfl}
* cue summing amplifier output: clips at about +-13 V
Bsrc cue 0 V = max(min({src}, 13), -13)
R1 cue n {R_IN:g}
{rside}
X1 0 n o1 opamp
D1 hw o1 D1N4148
R3 hw n {R_F:g}
C5 hw n {C_INT:g}
D2 o1 n D1N4148
{rect}
C1 a 0 {C_LP1:g}
R5 a b {R_LP2:g}
C2 b 0 {C_LP2:g}
C3 b bp {C_HP:g}
R6 bp 0 {R_HP:g}
X2 hy bp cmp opamp
R7 cmp hy 100k
R8 hy 0 {HYST_R}
R9 cmp qb 100k
R10 qb 0 22k
C4 lk qb 100n
Q1 lk qb 0 QN
R11 v5 la 1k
Dled la lk LED
R12 pfl pb 100k
Q2 qb pb 0 QN
.model LED D(IS=1e-24 N=2.2 RS=5)
.tran {step:g} {tstop} 0 {step:g}
.control
run
wrdata {out} i(V5) v(bp) v(cmp)
.endc
{OPAMP}{MODELS}.end
"""
        p = Path(d) / "c.cir"
        p.write_text(net)
        r = subprocess.run(["ngspice", "-b", str(p)], capture_output=True, text=True)
        if not out.exists():
            raise RuntimeError((r.stdout + r.stderr)[-3000:])
        t, i, bp, cmp_ = [], [], [], []
        for line in out.read_text().splitlines():
            c = line.split()
            if len(c) >= 6:
                t.append(float(c[0])); i.append(-float(c[1])); bp.append(float(c[3])); cmp_.append(float(c[5]))
    return t, i, bp, cmp_


def flashes(t, i, t0):
    """LED on-intervals after t0: (count of rising edges, shortest on or off interval in s, peak current)."""
    on = [x > 0.5e-3 for x in i]
    edges = [(t[k], on[k]) for k in range(1, len(t)) if on[k] != on[k - 1] and t[k] >= t0]
    rises = sum(1 for _, s in edges if s)
    gaps = [edges[k + 1][0] - edges[k][0] for k in range(len(edges) - 1)]
    return rises, (min(gaps) if gaps else float("nan")), max(i)


def case(label, f1, f2, dbu1, dbu2=None, tstop=12.0, t0=6.0, none=False, **kw):
    t, i, bp, _ = simulate(f1, f2, dbu1, dbu2, tstop=tstop, **kw)
    n, short, ipk = flashes(t, i, t0)
    beat = abs(f2 - f1) if f2 else 0.0
    want = beat * (tstop - t0)
    k0 = next(k for k, x in enumerate(t) if x >= t0)
    k1 = next(k for k, x in enumerate(t) if x >= tstop - (1.0 / beat if beat else 0.5))
    swing = (max(bp[k1:]) - min(bp[k1:])) / 2
    verdict = "ok" if abs(n - want) <= 1 and not (short < 0.2 / beat if beat and n else False) else "WRONG"
    if none:
        verdict = "ok, below the hysteresis" if n == 0 else "WRONG"
    if not beat:
        verdict = "ok" if n == 0 else "WRONG"
    s = f"shortest interval {short * 1e3:.0f} ms" if n else "no flashes"
    return f"  {label}: {n} flashes in {tstop - t0:g} s (beat rate gives {want:g}), {s}, {'envelope swing' if beat else 'ripple'} +-{swing * 1e3:.0f} mV, LED {ipk * 1e3:.2f} mA: {verdict}"


def edge():
    """LED current rise and fall time (10-90 %) at a 1 Hz beat."""
    t, i, _, _ = simulate(440, 441, 4, tstop=8.0, step=20e-6)
    top = max(i)
    k0 = next(k for k, x in enumerate(t) if x >= 6.0)
    out = []
    for rising in (True, False):
        for k in range(k0 + 1, len(t)):
            a, b = i[k - 1], i[k]
            if (rising and a < 0.1 * top <= b) or (not rising and a > 0.9 * top >= b):
                lim = 0.9 * top if rising else 0.1 * top
                j = next(j for j in range(k, len(t)) if (i[j] >= lim if rising else i[j] <= lim))
                out.append(t[j] - t[k])
                break
    return out


def main():
    L = []
    hyst = 13.0 * HYST_R / (100e3 + HYST_R)
    L.append("Beat LED on the cue bus (decision 216): one TL072, half-wave rectifier-summer, three poles near 3.3 Hz, 0.16 Hz high-pass,")
    L.append(f"comparator hysteresis +-{hyst * 1e3:.0f} mV; levels are per tone on each cue side (mono source on both sides unless noted)")
    L.append("")
    L.append("Mid range, 0 dBu = 0.775 Vrms")
    L.append(case("440 + 441 Hz at +4 dBu", 440, 441, 4))
    L.append(case("440 + 441 Hz, sawtooth, +4 dBu", 440, 441, 4, saw=True))
    L.append(case("440 + 445 Hz at -10 dBu (fast beat, low level)", 440, 445, -10, tstop=10.0))
    L.append(case("440 + 448 Hz at +4 dBu (fast beat)", 440, 448, 4, tstop=9.0))
    L.append(case("440 + 440.2 Hz at +4 dBu (slow beat)", 440, 440.2, 4, tstop=36.0))
    L.append(case("440 + 441 Hz, +4 and -8 dBu (unequal)", 440, 441, 4, -8))
    L.append(case("440 + 441 Hz at +4 dBu, one cue side only", 440, 441, 4, sides=1))
    L.append("")
    L.append("Bass (the half-wave question)")
    L.append(case("40 + 40.5 Hz at +4 dBu", 40, 40.5, 4, tstop=16.0))
    L.append(case("40 + 40.5 Hz, sawtooth, +4 dBu", 40, 40.5, 4, tstop=16.0, saw=True))
    L.append(case("40 + 40.5 Hz at +18 dBu (cue amplifier clipping)", 40, 40.5, 18, tstop=16.0))
    L.append(case("30 + 30.25 Hz at +4 dBu", 30, 30.25, 4, tstop=22.0))
    L.append(case("30 + 32 Hz at +4 dBu", 30, 32, 4, tstop=11.0))
    L.append("")
    L.append("Level range")
    for dbu in (18, -10, -20, -26, -32):   # -32 dBu is below the hysteresis: no flashes expected
        L.append(case(f"440 + 441 Hz at {dbu:+d} dBu", 440, 441, dbu, none=dbu < -30))
    L.append("")
    L.append("No beat: the LED must hold its state")
    L.append(case("440 Hz alone at +4 dBu", 440, 0, 4))
    L.append(case("30 Hz alone at +18 dBu (largest ripple)", 30, 0, 18))
    L.append(case("40 Hz sawtooth alone at +18 dBu", 40, 0, 18, saw=True))
    L.append("")
    L.append("PFL_ACT high (no PFL pressed): LED off")
    t, i, _, _ = simulate(440, 441, 4, tstop=6.0, pfl=5.0)
    L.append(f"  440 + 441 Hz at +4 dBu, PFL_ACT 5 V: LED peak {max(i) * 1e6:.1f} uA")
    r, f = edge()
    L.append("")
    L.append(f"LED current edges (10-90 %): rise {r * 1e3:.2f} ms, fall {f * 1e3:.2f} ms")
    L.append("")
    L.append("Alternative B for comparison: full-wave rectifier (one more op amp half; not needed)")
    L.append(case("40 + 40.5 Hz at +4 dBu, full-wave", 40, 40.5, 4, tstop=16.0, fullwave=True))
    L.append(case("30 + 32 Hz at +4 dBu, full-wave", 30, 32, 4, tstop=11.0, fullwave=True))
    text = "\n".join(L) + "\n"
    print(text)
    (Path(__file__).resolve().parent / "results.txt").write_text(text)


if __name__ == "__main__":
    main()
