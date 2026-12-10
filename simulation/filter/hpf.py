#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Channel high-pass study: a 12 dB/oct state-variable HPF beside the SSI2144 ladder.

[proposed] circuit, not a confirmed design. The HPF shares the card's cutoff control
(FCV, the output of the cutoff summer U107A) and its RESONANCE pot (QW) with the ladder;
two latching buttons pick the path: BYPASS as now, and HPF (released = LPF).

Per side: inverting summer -> integrator 1 -> integrator 2, an inverter for the output
polarity, and a damping cell from the output into integrator 2. The integrators and the
damping are SSI2162 cells (current in, current out, -33 mV/dB, the current passes like
through a resistor: datasheet Rev 1.2, p4), each followed by a TL072 half.

Resonance like the ladder's (target A, the user 2026-12-10): a fixed regeneration resistor RR
(inverted output into integrator 2's cell) works against the damping cell, so the net damping
crosses zero at a set position of the RESONANCE pot and the HPF self-oscillates beyond it. A
diode pair behind a divider (band-pass output into integrator 1's cell) adds damping as the
level rises: it sets the oscillation level and keeps a hot signal at the resonance off the
rails. The damping control is a mix of the pot's wiper QW and the node QLIM behind JP182, so
with JP182 open (resonance limit) the HPF stops short of oscillation like the ladder does.

Models: svf.lib (ideal exponential cell, TL072-like op amp). Cell distortion is not
modelled; noise and offsets are calculated from the datasheet's typical figures.

Run through run.py, or alone:  python3 simulation/filter/hpf.py
"""

import math
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE / "svf.lib"
DBU_REF = 0.7746

# ---- proposed values ---------------------------------------------------------------------------------------------
RI = 10e3        # integrator input resistors (SSI2162: 10k recommended, 3.75k to 100k)
RQ = 6.2e3       # damping input resistor: damping RI / RQ at equal cell gains
RR = 33e3        # regeneration resistor (inverted output into integrator 2's cell): damping -RI / RR
RL1, RL2 = 10e3, 5.6e3   # limiter divider from the band-pass output; a 1N4148W pair from its tap into integrator 1's cell
I_ON = 385e-6    # LM13700 bias at which the HPF starts to oscillate, JP182 fitted (ladder: about 406 to 424 on the
                 # reference chip, 350 to 450 by the datasheet; the pot's end gives 482)
Q_OPEN = 3.2     # HPF Q at the pot's end with JP182 open (peak about +10 dB, the ladder's there)
LAW_TC = 0.0033  # control law change per K [assumption: SSM2164-class, proportional to absolute temperature]
CI = 15e-9       # integrator capacitors (C0G): unity cell gain at 1.06 kHz, the ladder's mid position
RS = 10e3        # summer and inverter resistors
MVDB = 0.033     # SSI2162 control law, V/dB (positive attenuates)
# cutoff: FCV -> 3k6 -> the four integrator control pins (5k each, 4.5k to 5.5k) with 620R to AGND
RA, RB, RPIN, NPIN = 3.6e3, 620.0, 5e3, 4
# cutoff summer (filter_build.py): 100k in, V/oct feedback 192k nominal (182k to 202k with RV182)
RF_NOM = 192e3
LADDER_F0 = 1050.0   # Hz at 0 V of cutoff control (third EKB14 chip, BREADBOARD.md)
POT_CV = 15.1 / 3    # cutoff pot's end positions in CV volts (cutoff/run.py)
# resonance pot (filter_build.py): +15.1 V - R184 12k - RV183 10k reverse audio - two diodes - -15.1 V; each side's
# LM13700 bias through R120 36k, and through R123 30k too with JP182 fitted (the default)
QSPAN = 2 * 15.1 - 1.3
R184, RV183, R120, R123 = 12e3, 10e3, 36e3, 30e3
TAPER_B = 32.0   # audio taper: 15 % at half travel

EN_OPAMP = 18e-9          # TL072 input noise, V/rtHz (datasheet typical)
NOISE_10K_DBU = -99.0     # SSI2162 class AB, 10k in and out, 20 Hz to 20 kHz, unity gain (Rev 1.2, p2)
IOS_CELL = 150e-9         # SSI2162 output offset current, typical (p2)
VOS_OPAMP = 3e-3          # TL072 input offset, typical
KT4 = 4 * 1.380649e-23 * 300


def run_ngspice(netlist, outfile):
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "sim.cir").write_text(netlist)
        res = subprocess.run(["ngspice", "-b", "sim.cir"], capture_output=True, text=True, cwd=tmp)
        f = Path(tmp, outfile)
        if not f.exists():
            raise RuntimeError((res.stdout + res.stderr)[-2000:])
        return [[float(x) for x in line.split()] for line in f.read_text().splitlines() if line.strip()]


def circuit(vcf, vq, src="vi", vos=0.0, ios=0.0, vin=None):
    """The HPF as a flat netlist. src: the node or op amp that carries the AC 1 source
    (vi = signal input; s1, a1, b1, a2, aq, b2, s4 = a current into that node; g1..g4 = a voltage
    in series with that op amp's + input). vin: a transient source in place of the AC one."""
    vsrc = vin if vin else f"DC 0 AC {1 if src == 'vi' else 0}"

    def cur(node):
        return f"I{node} 0 {node} DC 0 AC {1 if src == node else 0}"

    def gnd(n):
        return f"Vg{n} g{n} 0 DC 0 AC {1 if src == f'g{n}' else 0}"

    return f"""* channel HPF (proposed)
.include {LIB}
Vi vi 0 {vsrc}
Vcf vcf 0 {vcf}
Vcq vcq 0 {vcf + vq}
* summer: hpn = -(vi + lp)
Ri vi s1 {RS}
Rl lp s1 {RS}
Rf s1 hpn {RS}
X1 g1 s1 hpn opamp vos={vos}
* integrator 1: bp
R1 hpn a1 {RI}
Xc1 a1 b1 vcf vcacell ios={ios}
C1 b1 bp {CI}
X2 g2 b1 bp opamp vos={vos}
* inverter: hp, the output, in the input's polarity
Rv hpn s4 {RS}
Rvf s4 hp {RS}
X4 g4 s4 hp opamp vos={vos}
* integrator 2: lp, with the damping cell from hp
R2 bp a2 {RI}
Rr hpn a2 {RR}
Xc2 a2 b2 vcf vcacell ios={ios}
Rq hp aq {RQ}
Xcq aq b2 vcq vcacell ios={ios}
C2 b2 lp {CI}
X3 g3 b2 lp opamp vos={vos}
* limiter: more damping as the band-pass level rises (1N4148-like pair)
Rl1 bp lx {RL1}
Rl2 lx 0 {RL2}
D1 lx a1 DLIM
D2 a1 lx DLIM
.model DLIM D(IS=2.52n RS=0.568 N=1.752 CJO=4p M=0.4 TT=20n)
{gnd(1)}
{gnd(2)}
{gnd(3)}
{gnd(4)}
{cur('s1')}
{cur('a1')}
{cur('b1')}
{cur('a2')}
{cur('aq')}
{cur('b2')}
{cur('s4')}
"""


def ac(vcf, vq, src="vi", points=100, f1=10, f2=200e3):
    """Rows of (f, |hp|, phase(hp) deg, |hpn|, |bp|, |lp|)."""
    rows = run_ngspice(circuit(vcf, vq, src) + f""".ac dec {points} {f1} {f2}
.control
run
wrdata ac.txt mag(v(hp)) ph(v(hp)) mag(v(hpn)) mag(v(bp)) mag(v(lp))
.endc
.end
""", "ac.txt")
    return [(r[0], r[1], math.degrees(r[3]), r[5], r[7], r[9]) for r in rows]


def db(x):
    return 20 * math.log10(max(x, 1e-12))


def cell_gain(vc):
    return 10 ** (-vc / (20 * MVDB))


def f_unity():
    return 1 / (2 * math.pi * RI * CI)


def divider(rpin=RPIN):
    rp = 1 / (1 / RB + NPIN / rpin)
    return rp / (RA + rp)


def vcf_of(cv, rf=RF_NOM, rpin=RPIN):
    """Integrator control voltage for a total cutoff control of cv volts (1 V/oct)."""
    return -cv * rf / 100e3 * divider(rpin)


def f0_sim(vcf, vq=0.0):
    """Frequency where the output leads the input by 90 degrees (the filter's natural frequency)."""
    rows = ac(vcf, vq, points=200, f1=5, f2=500e3)
    for a, b in zip(rows, rows[1:]):
        if (a[2] - 90) * (b[2] - 90) <= 0 and a[2] != b[2]:
            t = (a[2] - 90) / (a[2] - b[2])
            return a[0] * (b[0] / a[0]) ** t
    return float("nan")


# ---- shared resonance pot ----------------------------------------------------------------------------------------
def pot_fraction(p):
    """Reverse audio (C) taper: electrical fraction from the counter-clockwise end at rotation p (0..1)."""
    return 1 - (TAPER_B ** (1 - p) - 1) / (TAPER_B - 1)


def wiper(p, fitted=True):
    """(volts of the wiper above the pot's low end, LM13700 bias current per side in A)."""
    rside = 1 / (1 / R120 + 1 / R123) if fitted else R120
    f = pot_fraction(p)
    low = 1 / (1 / max(f * RV183, 1e-3) + 2 / rside)
    vw = QSPAN * low / (R184 + (1 - f) * RV183 + low)
    return vw, vw / rside


D0, DR = RI / RQ, RI / RR                  # damping at the pot's low end is D0 - DR
RSIDE = 1 / (1 / R120 + 1 / R123)
VW_ON = I_ON * RSIDE                       # wiper voltage at the designed onset, JP182 fitted
VW_END = wiper(1.0)[0]
KQ = 20 * MVDB * math.log10(D0 / DR) / VW_ON                                 # V of damping control per V of QW = QLIM
KQ_W = 20 * MVDB * math.log10(D0 / (DR + 1 / Q_OPEN)) / wiper(1.0, False)[0]   # QW's share (QLIM at the pot's low end)


def vq_of(p, fitted=True):
    return (KQ if fitted else KQ_W) * wiper(p, fitted)[0]


def damping(vq):
    """Net small-signal damping 1/Q; negative = self-oscillation (ideal op amps)."""
    return D0 * 10 ** (-vq / (20 * MVDB)) - DR


def d_of(p, fitted=True):
    return damping(vq_of(p, fitted))


def pot_at(vw):
    """Pot rotation (0..1) that gives vw volts at the wiper with JP182 fitted; nan past the end."""
    if vw > VW_END:
        return float("nan")
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if wiper(mid)[0] < vw else (lo, mid)
    return lo


def onset_vw(gain_db=0.0, law=1.0, dshift=0.0, vshift=0.0):
    """Wiper voltage at which the net damping crosses zero. gain_db: gain error of the damping path;
    law: the cells' V/dB relative to nominal; dshift: damping added by the op amps (negative);
    vshift: error of the control mix in wiper volts."""
    return 20 * MVDB * law * math.log10(10 ** (gain_db / 20) * D0 / (DR - dshift)) / KQ + vshift


# ---- large signal: oscillation and the limiter -------------------------------------------------------------------
def tran(vcf, vq, vin, f, cycles, keep, ppc=200):
    """Rows of (t, hp, bp, lp, hpn) for the last `keep` cycles of f."""
    t = 1 / f
    rows = run_ngspice(circuit(vcf, vq, vin=vin) + f""".tran {t/ppc} {t*cycles} {t*(cycles-keep)} {t/ppc}
.control
run
linearize v(hp) v(bp) v(lp) v(hpn)
wrdata tr.txt v(hp) v(bp) v(lp) v(hpn)
.endc
.end
""", "tr.txt")
    return [(r[0], r[1], r[3], r[5], r[7]) for r in rows]


def harmonic(rows, f, k):
    c = sum(r[1] * math.cos(2 * math.pi * k * f * r[0]) for r in rows)
    q = sum(r[1] * math.sin(2 * math.pi * k * f * r[0]) for r in rows)
    return 2 * math.hypot(c, q) / len(rows)


def thd(rows, f, top=9):
    return 100 * math.sqrt(sum(harmonic(rows, f, k) ** 2 for k in range(2, top + 1))) / harmonic(rows, f, 1)


def max_node(rows):
    return max(abs(v) for r in rows for v in r[1:])


def oscillation(vcf, vq, cycles=700):
    """Free-running state after a 10 mV kick: (frequency Hz, hp V rms, largest node V peak, THD %),
    or None if it dies away."""
    f0 = f_unity() * cell_gain(vcf)
    t = 1 / f0
    rows = tran(vcf, vq, f"PULSE(0 0.01 0 {t/100} {t/100} {t} 1)", f0, cycles, 20)
    rms = math.sqrt(sum(r[1] ** 2 for r in rows) / len(rows))
    if rms < 0.02:
        return None
    z = [a[0] - a[1] * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(rows, rows[1:]) if a[1] < 0 <= b[1]]
    f = (len(z) - 1) / (z[-1] - z[0])
    return f, rms, max_node(rows), thd(rows, f, 7)


def forced(vcf, vq, dbu, f, cycles=400):
    """Sine of dbu at f: (gain of the fundamental dB, largest node V peak, THD %)."""
    vp = DBU_REF * math.sqrt(2) * 10 ** (dbu / 20)
    rows = tran(vcf, vq, f"SIN(0 {vp} {f})", f, cycles, 10, ppc=400)
    return db(harmonic(rows, f, 1) / vp), max_node(rows), thd(rows, f)


def d_opamp(vcf):
    """Damping the op amps add (negative: their phase lag) at the designed onset, from the growth of a
    1 mV ring over 50 cycles."""
    f0 = f_unity() * cell_gain(vcf)
    t = 1 / f0
    rows = tran(vcf, KQ * VW_ON, f"PULSE(0 0.001 0 {t/100} {t/100} 1 2)", f0, 60, 55, ppc=400)
    e1 = max(abs(r[1]) for r in rows if t * 6 < r[0] < t * 8)
    e2 = max(abs(r[1]) for r in rows if t * 56 < r[0] < t * 58)
    return -2 * math.log(e2 / e1) / (2 * math.pi * 50)


# ---- noise -------------------------------------------------------------------------------------------------------
def a_weight(f):
    f2 = f * f
    ra = (12194 ** 2 * f2 * f2) / ((f2 + 20.6 ** 2) * math.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))
    return ra * 10 ** (2.0 / 20)


def cell_noise(gain):
    """Output noise current of one cell, A/rtHz. From the datasheet's -99 dBu at unity gain with 10k in and out,
    less the two resistors and the op amp. The change with gain is not in the datasheet: taken as
    sqrt((1 + gain^2) / 2) [assumption]."""
    e = DBU_REF * 10 ** (NOISE_10K_DBU / 20) / math.sqrt(20e3 - 20)
    e2 = e * e - 2 * KT4 * 10e3 - (2 * EN_OPAMP) ** 2
    return math.sqrt(e2) / 10e3 * math.sqrt((1 + gain * gain) / 2)


def noise(vcf, vq):
    """Output noise at hp, 20 Hz to 20 kHz: (dBu unweighted, dBu A-weighted)."""
    g, gq = cell_gain(vcf), cell_gain(vcf + vq)
    psd = {"s1": 3 * KT4 / RS, "a1": KT4 / RI, "a2": KT4 / RI + KT4 / RR, "aq": KT4 / RQ, "s4": 2 * KT4 / RS,
           "b1": cell_noise(g) ** 2, "b2": cell_noise(g) ** 2 + cell_noise(gq) ** 2,
           "g1": EN_OPAMP ** 2, "g2": EN_OPAMP ** 2, "g3": EN_OPAMP ** 2, "g4": EN_OPAMP ** 2}
    tot = None
    for src, s in psd.items():
        rows = ac(vcf, vq, src, points=40, f1=20, f2=20e3)
        if tot is None:
            tot = [[r[0], 0.0] for r in rows]
        for t, r in zip(tot, rows):
            t[1] += s * r[1] ** 2
    flat = aw = 0.0
    for (fa, pa), (fb, pb) in zip(tot, tot[1:]):
        df = fb - fa
        flat += (pa + pb) / 2 * df
        aw += (pa * a_weight(fa) ** 2 + pb * a_weight(fb) ** 2) / 2 * df
    return db(math.sqrt(flat) / DBU_REF), db(math.sqrt(aw) / DBU_REF)


# ---- DC offset and stability -------------------------------------------------------------------------------------
def dc_offset(vcf, vq, vos=VOS_OPAMP, ios=IOS_CELL):
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "sim.cir").write_text(circuit(vcf, vq, vos=vos, ios=ios) + ".control\nop\nprint v(hp)\n.endc\n.end\n")
        out = subprocess.run(["ngspice", "-b", "sim.cir"], capture_output=True, text=True, cwd=tmp).stdout
    for line in out.splitlines():
        if line.strip().startswith("v(hp)"):
            return float(line.split("=")[1])
    raise RuntimeError(out[-1500:])


def ring(vcf, vq):
    """Step response: ratio of the late ringing to the early ringing (above 1 = growing = unstable)."""
    f0 = f_unity() * cell_gain(vcf)
    t = 1 / f0
    rows = tran(vcf, vq, f"PULSE(0 0.01 0 {t/100} {t/100} 1 2)", f0, 60, 60)
    early = max(abs(r[1]) for r in rows if t * 5 < r[0] < t * 15)
    late = max(abs(r[1]) for r in rows if t * 45 < r[0] < t * 60)
    return late / max(early, 1e-15)


# ---- report ------------------------------------------------------------------------------------------------------
def main(ladder_ac=None):
    print("== HPF study [proposed]: 12 dB/oct state-variable high-pass, shared cutoff and resonance ==")
    print(f"Values: integrators {RI/1e3:g}k and {CI*1e9:g}n (unity cell gain at {f_unity():.0f} Hz), damping {RQ/1e3:g}k,")
    print(f"cutoff control FCV x {divider():.4f} (3k6, 620R and four 5k control pins): "
          f"{RF_NOM/100e3*divider()*1e3:.1f} mV per octave at the pins")
    print(f"(the cell needs {20*MVDB*math.log10(2)*1e3:.1f}).")
    print(f"Resonance: regeneration {RR/1e3:g}k (damping -{DR:.3f}) against the damping cell ({D0:.3f} at the pot's low end);")
    print(f"damping control {KQ*1e3:.1f} mV per volt of the wiper with JP182 fitted (QW and QLIM together), "
          f"{KQ_W*1e3:.1f} mV per volt of QW alone;")
    print(f"limiter {RL1/1e3:g}k / {RL2/1e3:g}k and a 1N4148W pair from the band-pass output into integrator 1's cell.")

    print()
    print("== HPF response against the RESONANCE pot (cutoff control 0 V, small signal) ==")
    print("LPF columns: the ladder at the same pot position (k = LM13700 bias / 100 uA, half compensation).")
    print("Pot taper taken as Alpha C: 85 % of the track at half travel [assumption]. osc. = self-oscillation.")
    print(f"{'JP182':>7} {'pot %':>6} {'bias uA':>8} {'LPF k':>6} {'LPF peak dB':>12} {'HPF 1/Q':>8} {'HPF Q':>6} {'HPF peak dB':>12}"
          f" {'peak Hz':>8} {'-3 dB Hz':>9} {'f0/10 dB':>9}")
    vcf0 = vcf_of(0.0)
    f0 = f_unity() * cell_gain(vcf0)
    for fitted, pots in ((True, (0, 0.1, 0.25, 0.35, 0.5, 0.75, 1.0)), (False, (0.25, 0.5, 1.0))):
        for p in pots:
            vw, ib = wiper(p, fitted)
            k = ib / 100e-6
            if ladder_ac and k < 3.95:
                r = ladder_ac([k])[k]
                lp = f"{r['pk_gain'] + 10 * math.log10(1 + k):.1f}" if r["pk_gain"] > r["dc_gain"] + 0.1 else "-"
            else:
                lp = "osc." if k >= 3.95 else "-"
            d = d_of(p, fitted)
            if d > 0:
                rows = ac(vcf0, vq_of(p, fitted), points=400)
                fpk, gpk = max(((r[0], r[1]) for r in rows), key=lambda x: x[1])
                f3 = f"{next((r[0] for r in rows if r[1] >= 10 ** (-3 / 20)), float('nan')):.0f}"
                g10 = f"{db(min(rows, key=lambda r: abs(r[0] - f0 / 10))[1]):.1f}"
                peak, pkf = (f"{db(gpk):.1f}", f"{fpk:.0f}") if db(gpk) > 0.3 else ("-", "-")
                q = f"{1/d:.2f}"
            else:
                q, peak, pkf, f3, g10 = "-", "osc.", "-", "-", "-"
            print(f"{'fitted' if fitted else 'open':>7} {p*100:>6.0f} {ib*1e6:>8.0f} {k:>6.2f} {lp:>12} {d:>8.3f} {q:>6} {peak:>12}"
                  f" {pkf:>8} {f3:>9} {g10:>9}")

    print()
    print("== Where the HPF starts to oscillate (JP182 fitted): wiper volts, the ladder's bias there, pot position ==")
    print(f"The pot's end is {VW_END:.2f} V ({VW_END/RSIDE*1e6:.0f} uA). The ladder starts at about 406 to 424 uA on the reference chip")
    print("(pot 46 to 53 %), 350 to 450 uA by the datasheet. Cell gain matching and the control law's change with")
    print("temperature are not from the datasheet [assumption: 1 dB, and +0.33 % per K].")
    dt = 57 - 25
    cases = [("nominal, 25 C, low and mid cutoff", {}),
             ("damping path gain +1 dB", {"gain_db": 1}), ("damping path gain -1 dB", {"gain_db": -1}),
             ("inside air 57 C (decision 167)",{"law": 1 + LAW_TC * dt}), ("5 C", {"law": 1 - LAW_TC * 20}),
             ("control mix +0.3 V (rails 2 % apart)", {"vshift": 0.3}), ("control mix -0.3 V", {"vshift": -0.3}),
             ("57 C, +1 dB and +0.3 V together", {"gain_db": 1, "law": 1 + LAW_TC * dt, "vshift": 0.3}),
             ("5 C, -1 dB and -0.3 V together", {"gain_db": -1, "law": 1 - LAW_TC * 20, "vshift": -0.3})]
    for f in (45, 1050, 12000, 34000):
        cases.append((f"op amps at f0 = {f} Hz", {"dshift": d_opamp(vcf_of(math.log2(f / LADDER_F0)))}))
    print(f"{'case':<40} {'wiper V':>8} {'bias uA':>8} {'pot %':>6} {'1/Q at the end':>15}")
    for name, kw in cases:
        vw = onset_vw(**kw)
        pot = pot_at(vw)
        vend = (VW_END - kw.get("vshift", 0)) / kw.get("law", 1)
        dend = 10 ** (kw.get("gain_db", 0) / 20) * D0 * 10 ** (-KQ * vend / (20 * MVDB)) - DR + kw.get("dshift", 0)
        print(f"{name:<40} {vw:>8.2f} {vw/RSIDE*1e6:>8.0f} {('none' if pot != pot else f'{pot*100:.0f}'):>6} {dend:>15.3f}")

    print()
    print("== Self-oscillation: level at the HPF output, largest internal node, distortion (JP182 fitted) ==")
    print("Ladder on the bench: up to about 0.9 V rms, 45 Hz to 12 kHz.")
    print(f"{'f0 Hz':>7} {'pot %':>6} {'1/Q':>7} {'osc. Hz':>8} {'V rms':>6} {'node V pk':>10} {'THD %':>6}")
    for f, p in ((1050, 0.35), (1050, 0.5), (1050, 0.6), (1050, 0.75), (1050, 1.0), (45, 1.0), (12000, 1.0), (34000, 1.0)):
        v = vcf_of(math.log2(f / LADDER_F0))
        o = oscillation(v, vq_of(p), cycles=2500 if p < 0.6 else 700)
        txt = "none" if o is None else f"{o[0]:>8.0f} {o[1]:>6.2f} {o[2]:>10.2f} {o[3]:>6.2f}"
        print(f"{f:>7} {p*100:>6.0f} {d_of(p):>7.3f} {txt}")
    o = oscillation(vcf0, vq_of(1.0, False), cycles=400)
    print(f"JP182 open, pot at the end: {'no oscillation' if o is None else 'OSCILLATES'}")

    print()
    print("== Sine at the resonant frequency (1.06 kHz): gain in dB / largest internal node in V peak, against level ==")
    print("The op amps clip at about 13 V. Nominal level +4 dBu; the input stage's soft clip starts at about +14 dBu.")
    levels = (-20, -6, 4, 14, 20)
    print(f"{'RESONANCE':<24}" + "".join(f"{f'{lv:+d} dBu':>16}" for lv in levels))
    for name, p, fitted in (("0", 0, True), ("25 %", 0.25, True), ("100 % (oscillating)", 1.0, True), ("100 %, JP182 open", 1.0, False)):
        cells = []
        for lv in levels:
            g, pk, _ = forced(vcf0, vq_of(p, fitted), lv, f0)
            cells.append(f"{g:+.1f} / {pk:.1f}")
        print(f"{name:<24}" + "".join(f"{c:>16}" for c in cells))

    print()
    print("== Distortion the limiter adds, RESONANCE at 0: THD % of a sine at multiples of the cutoff (1.06 kHz) ==")
    print("(ideal cells: the SSI2162's own 0.05 % typical comes on top. Ladder, hot drive, cutoff a decade above")
    print("the tone: 1.3 % at +4 dBu.)")
    print(f"{'f / f0':>7} {'+4 dBu':>8} {'+14 dBu':>8} {'+20 dBu':>8}")
    for m in (0.5, 1, 2, 5, 10):
        print(f"{m:>7g} " + " ".join(f"{forced(vcf0, 0.0, lv, f0 * m, cycles=60)[2]:>8.3f}" for lv in (4, 14, 20)))

    print()
    print("== Shared cutoff: both filters against the total cutoff control (1 V/oct) ==")
    print("Ladder: 1050 Hz x 2^CV (measured on the breadboard: 45 Hz to 12 kHz at the pot's ends).")
    print("HPF f0 simulated (Q at minimum); worst case = V/oct trim at 182k or 202k and control pins at 5.5k or 4.5k.")
    print(f"{'CV V':>6} {'ladder Hz':>10} {'HPF f0 Hz':>10} {'cell dB':>8} {'error oct':>10} {'worst oct':>10}")
    for cv in (-POT_CV, -4, -2, 0, 2, 4, POT_CV):
        f = f0_sim(vcf_of(cv))
        lad = LADDER_F0 * 2 ** cv
        worst = max(abs(math.log2(f_unity() * cell_gain(vcf_of(cv, rf, rp)) / lad))
                    for rf in (182e3, 202e3) for rp in (4.5e3, 5.5e3))
        print(f"{cv:>6.2f} {lad:>10.0f} {f:>10.0f} {db(cell_gain(vcf_of(cv))):>8.1f} {math.log2(f/lad):>10.3f} {worst:>10.2f}")

    print()
    print("== Top of the range (TL072-like op amp, ideal cells) ==")
    print("CV 5.03 V is the pot's end; about 6 V is the FCV clamp (decision 165). Peaks are small-signal; the last")
    print("columns are the self-oscillation with the pot at its end, JP182 fitted.")
    print(f"{'CV V':>6} {'f0 Hz':>8} {'cell dB':>8} {'peak dB, RES 0':>15} {'peak dB, JP182 open end':>24} {'osc. V rms':>11} {'node V pk':>10}")
    for cv in (3.5, 4.2, POT_CV, 5.5, 6.0):
        v = vcf_of(cv)
        pk = [db(max(r[1] for r in ac(v, vq, points=200, f1=100, f2=2e6))) for vq in (0.0, vq_of(1.0, False))]
        o = oscillation(v, vq_of(1.0))
        print(f"{cv:>6.2f} {f_unity()*cell_gain(v):>8.0f} {db(cell_gain(v)):>8.1f} {pk[0]:>15.1f} {pk[1]:>24.1f} {o[1]:>11.2f} {o[2]:>10.2f}")

    print()
    print("== Output noise of the HPF, 20 Hz to 20 kHz (datasheet typical figures; cell noise against gain assumed) ==")
    print("res: 0 = RESONANCE at 0; lim = the pot's end with JP182 open (Q about 3.2).")
    print(f"{'f0 Hz':>7} {'res':>6} {'dBu':>7} {'dBu A':>7} {'SNR at +4 dBu, A':>17}")
    for cv in (math.log2(45 / LADDER_F0), 0.0, math.log2(12000 / LADDER_F0)):
        for name, vq in (("0", 0.0), ("lim", vq_of(1.0, False))):
            n, na = noise(vcf_of(cv), vq)
            print(f"{LADDER_F0 * 2 ** cv:>7.0f} {name:>6} {n:>7.1f} {na:>7.1f} {4 - na:>17.1f}")

    print()
    print("== DC at the HPF output before its coupling capacitor ==")
    print(f"Every cell {IOS_CELL*1e9:.0f} nA output offset (typical) and every op amp {VOS_OPAMP*1e3:.0f} mV, all one sign.")
    print(f"{'f0 Hz':>7} {'cell dB':>8} {'DC mV':>8}")
    for f in (35, 45, 100, 300, 1000, 12000):
        v = vcf_of(math.log2(f / LADDER_F0))
        print(f"{f:>7} {db(cell_gain(v)):>8.1f} {dc_offset(v, 0.0)*1e3:>8.1f}")

    print()
    print("== The two buttons: passband gain and polarity of each path ==")
    rows = ac(vcf_of(-POT_CV), 0.0, points=50)
    g1k = min(rows, key=lambda r: abs(r[0] - 1000))
    print("BYPASS pressed, HPF either: 0.00 dB, non-inverting (the dry signal)")
    print("BYPASS released, HPF released (LPF): unity below the cutoff by R111/R161 (breadboard test 5: +0.07 dB)")
    print(f"BYPASS released, HPF pressed: {db(g1k[1]):+.2f} dB at 1 kHz with the cutoff at the pot's low end, "
          f"phase {g1k[2]:+.1f} deg (non-inverting)")


if __name__ == "__main__":
    main()
