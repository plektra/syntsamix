#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Channel cutoff summer U107A with the back-to-back zener clamp (decision 165).

DC sweep of the total cutoff control (pot plus CV, in CV volts at 1 V/oct) through the
inverting summer (100k input, fixed 192k feedback: FCV is -1.92 V/oct) with two zeners back
to back across the feedback. The V/OCT trimmer sits in the ladder branch (decision 230): a 10k
rheostat from FCV to a node that feeds both SSI2144 frequency pins through 91k / 1k, set here
for a -18 / -19 / -20 mV/oct chip and at its two ends; each pin also has its 1M offset trim
(decision 256; at its end, +-15.1 V, for the worst case). Until decision 230 the trimmer was in the
summer's feedback and also scaled CV OUT and the HPF. For each zener type at both ends of its
tolerance it reports:
  - the largest error inside the pot's range (+-5.03 V: the pot across +-15.1 V through
    300k), in octaves, against the unclamped line;
  - the clamp level of FCV;
  - the extreme pin voltage, to compare with the SSI2144 datasheet (Rev 3.0, p2/p5):
    specified range -120 to +150 mV, dropout above about +175 mV, recovery at about
    +135 mV.
Then the trim range, what one OFFSET trimmer does to the other side, and the CV OUT scale.

The zener knee below the datasheet's 0.5 mA curves is not specified: NBV (breakdown
emission coefficient) is swept over 2, 4 and 6 as a soft-to-softer knee assumption.
Leakage: 70 Mohm across each zener (0.1 uA at 7-8 V, the datasheet maximum).

Requires ngspice on PATH. Standard library only.

Usage:  python3 simulation/cutoff/run.py
"""

import subprocess
import tempfile
from pathlib import Path

OPAMP = """
.subckt opamp inp inn out
* TL072-like (as simulation/compressor/run.py): 200k DC gain, swings to about +-13.5 V
B1 0 n1 I = max(min(1e-3*(V(inp)-V(inn)), 0.69e-3), -0.69e-3)
R1 n1 0 2e8
C1 n1 0 53p
D1 n1 hi DCL
D2 lo n1 DCL
Vhi hi 0 13
Vlo lo 0 -13
E1 n2 0 n1 0 1
R2 n2 n3 1k
C2 n3 0 15p
E2 o 0 n3 0 1
Ro o out 50
.model DCL D(IS=1e-12 RS=1)
.ends
"""

# BZT52 series, hongjiacheng datasheet Rev 2.1: VZ min / max at 5 mA
ZENERS = {"C9V1": (8.65, 9.56), "C10": (9.50, 10.50), "C11": (10.45, 11.55), "C12": (11.40, 12.60)}
VPOT = 15.1 / 3          # pot full scale in CV volts (R181 + R188 = 300k against R182 100k)
VTRIM = 15.1             # OFFSET trimmer at its end: about +-15 mV at the pin through ROFS
ROFS = 1e6               # R109 / R159 (decision 256; was 470k, about +-32 mV)
RF, RL, RTRIM = 192e3, 91e3, 10e3    # summer feedback, per-side ladder input, V/OCT rheostat


def rheostat(mv_oct):
    """Rheostat setting for a chip of mv_oct: pin scale = RF/100k * 1k' / (RL + 1k' + 2 R), 1k' = 1k || ROFS."""
    leg = 1 / (1 / 1e3 + 1 / ROFS)
    return (RF / 100e3 * leg / (mv_oct * 1e-3) - RL - leg) / 2


def netlist(vz, nbv, rt, vtrim, clamp=True, vtrim2=None):
    vtrim2 = vtrim if vtrim2 is None else vtrim2
    z = ""
    if clamp:   # D184 cathode on the summing node, D185 cathode on FCV, anodes joined
        z = f"""Dz1 m s ZD
Dz2 m fcv ZD
Rlk1 s m 70Meg
Rlk2 fcv m 70Meg
.model ZD D(IS=1e-14 N=1 RS=10 BV={vz} IBV=5m NBV={nbv})"""
    return f"""* cutoff summer with clamp
Vt vt 0 0
Rin vt s 100k
Rf s fcv {RF}
C181 s fcv 22p
X1 0 s fcv opamp
{z}
RV182 fcv ld {max(rt, 1e-3)}
R110 ld pin {RL}
R108 pin 0 1k
Vtr tr 0 {vtrim}
R109 tr pin {ROFS}
R160 ld pin2 {RL}
R158 pin2 0 1k
Vtr2 tr2 0 {vtrim2}
R159 tr2 pin2 {ROFS}
{OPAMP}
.dc Vt -17 17 0.05
.control
run
wrdata out.txt v(fcv) v(pin) v(pin2)
.endc
.end
"""


def sim(**k):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "c.cir").write_text(netlist(**k))
        subprocess.run(["ngspice", "-b", "c.cir"], cwd=d, capture_output=True, check=True)
        rows = [list(map(float, l.split())) for l in Path(d, "out.txt").read_text().splitlines() if l.strip()]
    return [(r[0], r[1], r[3]) for r in rows]   # total CV, FCV, pin


def main():
    settings = [(f"{m} mV", rheostat(m)) for m in (18, 19, 20)] + [("end 0", 0.0)]
    out = [f"Cutoff summer clamp (decisions 165, 230, 256): pot range +-{VPOT:.2f} V CV; OFFSET trimmer at its end for the extremes",
           "Columns: zener, tolerance end, V/OCT trimmer set for a chip of that scale (end 0: rheostat at 0), worst error inside",
           "the pot range (oct), FCV clamp (V), pin extremes (mV). SSI2144: -120..+150 mV specified, dropout > ~+175 mV, recovery ~+135 mV."]
    for nbv in (2, 4, 6):
        out.append(f"\nknee NBV = {nbv}")
        for name, (lo, hi) in ZENERS.items():
            for tol, vz in (("min", lo), ("max", hi)):
                for label, rt in settings:
                    free = sim(vz=vz, nbv=nbv, rt=rt, vtrim=0, clamp=False)
                    ref = {round(v, 3): p for v, _, p in free}
                    s_oct = abs(ref[1.0] - ref[0.0])    # pin volts per CV volt
                    base = sim(vz=vz, nbv=nbv, rt=rt, vtrim=0)
                    err = max(abs(p - ref[round(v, 3)]) / s_oct for v, _, p in base if abs(v) <= VPOT + 1e-9)
                    fmax = max(f for _, f, _ in base)
                    pmax = max(p for _, _, p in sim(vz=vz, nbv=nbv, rt=rt, vtrim=VTRIM))
                    pmin = min(p for _, _, p in sim(vz=vz, nbv=nbv, rt=rt, vtrim=-VTRIM))
                    out.append(f"{name:5} {tol}  {label:6} err {err:5.3f} oct  FCV +-{fmax:5.2f} V  pin {pmax*1e3:+6.1f} / {pmin*1e3:+6.1f} mV")
    b = sim(vz=11, nbv=4, rt=0, vtrim=0, clamp=False)
    out.append(f"\nno clamp (end 0): FCV {max(x[1] for x in b):+.2f} / {min(x[1] for x in b):+.2f} V, "
               f"pin {max(x[2] for x in b)*1e3:+.1f} / {min(x[2] for x in b)*1e3:+.1f} mV before the trim")

    def scale(rt, **k):
        d = {round(v, 2): (f, p) for v, f, p in sim(vz=11, nbv=4, rt=rt, vtrim=0, **k)}
        return (d[3.0][1] - d[-3.0][1]) / 6 * 1e3, (d[3.0][0] - d[-3.0][0]) / 6
    out.append("\nV/OCT trimmer: rheostat, pin scale (mV/oct), FCV scale (V/oct)")
    for rt in (0, 2.5e3, 5e3, 7.5e3, 10e3):
        a, f = scale(rt)
        out.append(f"  {rt/1e3:4.1f}k   {a:7.2f}   {f:6.3f}")
    out.append("  set for a chip of 18.0 / 18.4 / 19.0 / 19.6 / 19.9 / 20.0 mV/oct: "
               + " / ".join(f"{rheostat(m)/1e3:.1f}k" for m in (18.0, 18.4, 19.0, 19.6, 19.9, 20.0)))

    def pins(rt, v1, v2):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "c.cir").write_text(netlist(vz=11, nbv=4, rt=rt, vtrim=v1, vtrim2=v2))
            subprocess.run(["ngspice", "-b", "c.cir"], cwd=d, capture_output=True, check=True)
            rows = [list(map(float, l.split())) for l in Path(d, "out.txt").read_text().splitlines() if l.strip()]
        mid = min(rows, key=lambda q: abs(q[0]))
        return mid[3] * 1e3, mid[5] * 1e3
    out.append("\nOFFSET trims, worst case (rheostat 10k), cutoff control at 0 V: left trim from end to end")
    a, b = pins(RTRIM, -VTRIM, 0), pins(RTRIM, VTRIM, 0)
    out.append(f"  left pin moves {b[0]-a[0]:.2f} mV, right pin {b[1]-a[1]:.4f} mV ({(b[1]-a[1])/19*1200:.2f} cents)")
    out.append("\nCV OUT (R189 100k, R190 51k + R191 2k, R192 1k), V per CV volt into 100k / 50k / open")
    g = RF / 100e3 * 53 / 100
    out.append("  " + " / ".join(f"{g * k:.4f}" for k in (100 / 101, 50 / 51, 1)))
    out.append("  fifth card of a chain into 50k inputs: "
               f"{((g * 50 / 51) ** 4 - 1) * 100:+.1f} % of scale, resistor tolerance not counted")
    text = "\n".join(out)
    print(text)
    Path(__file__).resolve().parent.joinpath("results.txt").write_text(text + "\n")


if __name__ == "__main__":
    main()
