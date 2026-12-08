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
RQ = 7.5e3       # damping input resistor: Q = RQ / RI at equal cell gains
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
Q_MAX = 4.0      # HPF Q at the pot's end with JP182 fitted (sets the control scale KQ below)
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


def circuit(vcf, vq, src="vi", vos=0.0, ios=0.0):
    """The HPF as a flat netlist. src: the node or op amp that carries the AC 1 source
    (vi = signal input; s1, a1, b1, a2, aq, b2, s4 = a current into that node; g1..g4 = a voltage
    in series with that op amp's + input)."""
    def cur(node):
        return f"I{node} 0 {node} DC 0 AC {1 if src == node else 0}"

    def gnd(n):
        return f"Vg{n} g{n} 0 DC 0 AC {1 if src == f'g{n}' else 0}"

    return f"""* channel HPF (proposed)
.include {LIB}
Vi vi 0 DC 0 AC {1 if src == 'vi' else 0}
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
Xc2 a2 b2 vcf vcacell ios={ios}
Rq hp aq {RQ}
Xcq aq b2 vcq vcacell ios={ios}
C2 b2 lp {CI}
X3 g3 b2 lp opamp vos={vos}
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


Q0 = RQ / RI
KQ = 20 * MVDB * math.log10(Q_MAX / Q0) / wiper(1.0)[0]   # V of damping control per V of wiper


def vq_of(p, fitted=True):
    return KQ * wiper(p, fitted)[0]


def q_of(p, fitted=True):
    return Q0 * 10 ** (vq_of(p, fitted) / (20 * MVDB))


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
    psd = {"s1": 3 * KT4 / RS, "a1": KT4 / RI, "a2": KT4 / RI, "aq": KT4 / RQ, "s4": 2 * KT4 / RS,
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
    net = circuit(vcf, vq).replace("Vi vi 0 DC 0 AC 1", f"Vi vi 0 PULSE(0 0.01 0 {t/100} {t/100} 1 2)")
    rows = run_ngspice(net + f""".tran {t/200} {t*60} 0 {t/200}
.control
run
wrdata tr.txt v(hp)
.endc
.end
""", "tr.txt")
    early = max(abs(r[1]) for r in rows if t * 5 < r[0] < t * 15)
    late = max(abs(r[1]) for r in rows if t * 45 < r[0] < t * 60)
    return late / max(early, 1e-15)


# ---- report ------------------------------------------------------------------------------------------------------
def main(ladder_ac=None):
    clip_dbu = db(13 / math.sqrt(2) / DBU_REF)
    print("== HPF study [proposed]: 12 dB/oct state-variable high-pass, shared cutoff and resonance ==")
    print(f"Values: integrators {RI/1e3:g}k and {CI*1e9:g}n (unity cell gain at {f_unity():.0f} Hz), damping {RQ/1e3:g}k,")
    print(f"cutoff control FCV x {divider():.4f} (3k6, 620R and four 5k control pins): "
          f"{RF_NOM/100e3*divider()*1e3:.1f} mV per octave at the pins")
    print(f"(the cell needs {20*MVDB*math.log10(2)*1e3:.1f}); resonance control {KQ*1e3:.1f} mV per volt of the pot's wiper.")

    print()
    print("== HPF response against the RESONANCE pot (cutoff control 0 V, JP182 fitted) ==")
    print("LPF columns: the ladder at the same pot position (k = LM13700 bias / 100 uA, half compensation).")
    print("Pot taper taken as Alpha C: 85 % of the track at half travel [assumption].")
    print(f"{'pot %':>6} {'bias uA':>8} {'LPF k':>6} {'LPF peak dB':>12} {'HPF Q':>6} {'HPF peak dB':>12} {'peak Hz':>8}"
          f" {'-3 dB Hz':>9} {'f0/10 dB':>9} {'20 kHz dB':>10}")
    vcf0 = vcf_of(0.0)
    for p in (0, 0.25, 0.5, 0.75, 1.0):
        vw, ib = wiper(p)
        k = ib / 100e-6
        if ladder_ac and k < 3.95:
            r = ladder_ac([k])[k]
            lp = f"{r['pk_gain'] + 10 * math.log10(1 + k):.1f}" if r["pk_gain"] > r["dc_gain"] + 0.1 else "-"
        else:
            lp = "osc." if k >= 3.95 else "-"
        rows = ac(vcf0, vq_of(p), points=200)
        fpk, gpk = max(((r[0], r[1]) for r in rows), key=lambda x: x[1])
        f3 = next((r[0] for r in rows if r[1] >= 10 ** (-3 / 20)), float("nan"))
        f0 = f_unity() * cell_gain(vcf0)
        g10 = min(rows, key=lambda r: abs(r[0] - f0 / 10))[1]
        g20k = min(rows, key=lambda r: abs(r[0] - 20e3))[1]
        peak = f"{db(gpk):.1f}" if db(gpk) > 0.3 else "-"
        pkf = f"{fpk:.0f}" if db(gpk) > 0.3 else "-"
        print(f"{p*100:>6.0f} {ib*1e6:>8.0f} {k:>6.2f} {lp:>12} {q_of(p):>6.2f} {peak:>12} {pkf:>8} {f3:>9.0f}"
              f" {db(g10):>9.1f} {db(g20k):>10.2f}")
    vw_o, ib_o = wiper(1.0, fitted=False)
    print(f"JP182 open (resonance limit): bias at the pot's end {ib_o*1e6:.0f} uA (k = {ib_o/100e-6:.2f}); "
          f"the wiper then rises to {vw_o:.1f} V and the HPF Q to {q_of(1.0, False):.1f} unless its tap is buffered.")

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
    print("== Top of the range: Q rise and stability (TL072-like op amp, ideal cells) ==")
    print("CV 5.03 V is the pot's end; about 6 V is the FCV clamp (decision 165). ring = late / early step ringing.")
    print(f"{'CV V':>6} {'f0 Hz':>8} {'cell dB':>8} {'peak dB, Q min':>15} {'peak dB, Q max':>15} {'ring, Q max':>12}")
    for cv in (3.5, 4.2, POT_CV, 5.5, 6.0):
        v = vcf_of(cv)
        pk = [db(max(r[1] for r in ac(v, vq_of(p), points=200, f1=100, f2=2e6))) for p in (0, 1)]
        print(f"{cv:>6.2f} {f_unity()*cell_gain(v):>8.0f} {db(cell_gain(v)):>8.1f} {pk[0]:>15.1f} {pk[1]:>15.1f} {ring(v, vq_of(1.0)):>12.3f}")

    print()
    print("== Headroom: input level at which the first op amp reaches +-13 V (sine at the worst frequency) ==")
    print(f"Clip at the op amp outputs: {clip_dbu:.1f} dBu. Nominal level +4 dBu, soft-clip onset about +14 dBu.")
    print(f"{'pot %':>6} {'HPF Q':>6} {'max node gain dB':>17} {'node':>5} {'clean up to dBu':>16}")
    for p in (0, 0.5, 0.75, 1.0):
        rows = ac(vcf0, vq_of(p), points=200)
        best = max(((db(max(r[i] for r in rows)), n) for i, n in ((1, "hp"), (4, "bp"), (5, "lp"))), key=lambda x: x[0])
        print(f"{p*100:>6.0f} {q_of(p):>6.2f} {best[0]:>17.1f} {best[1]:>5} {clip_dbu - best[0]:>16.1f}")

    print()
    print("== Output noise of the HPF, 20 Hz to 20 kHz (datasheet typical figures; cell noise against gain assumed) ==")
    print(f"{'f0 Hz':>7} {'pot %':>6} {'dBu':>7} {'dBu A':>7} {'SNR at +4 dBu, A':>17}")
    for cv in (math.log2(45 / LADDER_F0), 0.0, math.log2(12000 / LADDER_F0)):
        for p in (0, 1.0):
            n, na = noise(vcf_of(cv), vq_of(p))
            print(f"{LADDER_F0 * 2 ** cv:>7.0f} {p*100:>6.0f} {n:>7.1f} {na:>7.1f} {4 - na:>17.1f}")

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
