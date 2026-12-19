#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Channel card BALANCE control: the control split after the Level sheet's summer (decision 227).
Confirmed by the user 2026-12-19; the circuit is not drawn yet.

The summer's output VC (run.py; -33 mV/dB, a positive VC lowers the gain) no longer feeds both
SSI2162 control pins. Each side gets VC plus a positive offset when the knob is turned away
from it:

  RV   BALANCE pot, 100 k linear with centre detent (Alpha, T18 shaft), wiper W
  RE / RH per end: RE from +15 V (clockwise end) or -15 V to the pot's end, RH from that end to AGND.
       They feed the track from about +-10.5 V behind 2.7 k: the load can then bend the law without
       overloading the track near the stop, and the wiper stays inside the TL072's input range (+-9 V)
  RL   from W to AGND: the load that bends the pot's law (little near the centre, fast near the stops)
  CW   from W to AGND: smooths the wiper
  A1   follower on W -> BP;  A2 inverter (RI, RI) -> BN = -BP
  per side (L from BP: clockwise cuts L; R from BN: anticlockwise cuts R):
       B -D- K, RG from K to AGND: K = 0 until B passes the diode's knee, then B minus the diode
       P: RA from VC, RK from K; amplifier non-inverting on P with RF and RS1 + RS2 to AGND
With RS1 + RS2 = RK + RG and RF = RA the amplifier's gain undoes the divider at P, so with the
diode off the side repeats VC whatever the fader, mute or ducking do; the knee is referred to
AGND, not to VC, so the balance does not move with the fader. (A first version mixed the diode
straight into a follower's input: its knee followed VC, the cut at 60 % rotation went from 4 dB to
nothing between fader 0 and -20 dB, and both sides lost 0.5 dB at the top of the fader.)

The op amps are ideal for offset here: the real L/R match at centre is the difference of the two
side amplifiers' input offsets times 1.37, at 33 mV per dB, plus the resistor ratios times VC
(nothing at fader 0 dB, where VC is 0 V).

A1 and A2 use the TL072-like model of simulation/compressor, the two side amplifiers the
OPA2171-like model of run.py.

Requires ngspice on PATH. Standard library only.

Usage:  python3 simulation/level/balance.py
"""

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("level_run", Path(__file__).resolve().parent / "run.py")
_level = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_level)
OPAMP, MODELS, RRO, MV_PER_DB, run = _level.OPAMP, _level.MODELS, _level.RRO, _level.MV_PER_DB, _level.run

# confirmed values (E24)
VALUES = dict(rp=100e3, re=3.9e3, rh=9.1e3, rl=24e3, cw=1e-6, ri=33e3, ra=10e3, rk=24e3, rg=3.3e3, rf=10e3, rs1=24e3, rs2=3.3e3)
TRACK_W = 0.05      # Alpha RD901F, B taper: rated track power (hardware/CLAUDE.md, decisions 129 and 131)

# fader positions for the cross-checks: VC from results.txt of run.py (gain = -VC / 33 mV)
FADERS = [("+10 dB", -0.333), ("0 dB", 0.0), ("-20 dB", 0.647), ("-40 dB", 1.366)]


def circuit(x, vc=0.0, temp=25.0, extra="", **over):
    """x: knob rotation, 0 = fully anticlockwise, 0.5 = centre, 1 = fully clockwise. vc: the summer's output."""
    v = dict(VALUES, **over)
    xs = min(max(x, 1e-6), 1 - 1e-6)
    return f"""* balance control split
.options TEMP={temp} TNOM=25
Vcc vcc 0 15
Vee vee 0 -15
Vc vc 0 {vc}
REP vcc ep {v['re']:.6g}
RHP ep 0 {v['rh']:.6g}
REN vee en {v['re']:.6g}
RHN en 0 {v['rh']:.6g}
Rup ep w {v['rp'] * (1 - xs):.6g}
Rdn w en {v['rp'] * xs:.6g}
RL w 0 {v['rl']:.6g}
CW w 0 {v['cw']:.6g}
X1 w bpo bpo opamp
Vib bpo bp 0
RI1 bp ni {v['ri']:.6g}
RI2 ni bn {v['ri']:.6g}
X2 0 ni bn opamp
DL bp kl D1N4148
RGL kl 0 {v['rg']:.6g}
RKL kl pl {v['rk']:.6g}
RAL vc pl {v['ra']:.6g}
X3 pl ml vcl rro
RFL ml vcl {v['rf']:.6g}
RSL1 ml sl {v['rs1']:.6g}
RSL2 sl 0 {v['rs2']:.6g}
DR bn kr D1N4148
RGR kr 0 {v['rg']:.6g}
RKR kr pr {v['rk']:.6g}
RAR vc pr {v['ra']:.6g}
X4 pr mr vcr rro
RFR mr vcr {v['rf']:.6g}
RSR1 mr sr {v['rs1']:.6g}
RSR2 sr 0 {v['rs2']:.6g}
{extra}{OPAMP}{RRO}{MODELS}.end
"""


OP = """.control
op
let vl=v(vcl)
let vr=v(vcr)
let vt=v(w)
let iup=v(ep)-v(w)
let ibp=-i(vib)
print vl
print vr
print vt
print iup
print ibp
.endc
"""


def point(x, vc=0.0, **kw):
    r = run(circuit(x, vc, extra=OP, **kw))
    return (vc - r["vl"]) / MV_PER_DB, (vc - r["vr"]) / MV_PER_DB, r["vt"], r["iup"], r["ibp"]


def rotation_for(db, **kw):
    """Clockwise rotation from centre (fraction of the half turn) at which L is cut by db."""
    lo, hi = 0.5, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if -point(mid, **kw)[0] < db:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2 - 0.5


def track_stress(**over):
    """Worst track current density against the rating: the load current through the short piece of track
    between the wiper and the nearer end. Rated current = sqrt(P / R) for the whole track."""
    v = dict(VALUES, **over)
    rated = (TRACK_W / v["rp"]) ** 0.5
    worst = (0.0, 0.5)
    for k in range(501, 1000):
        x = k / 1000
        iup = point(x, **over)[3] / (v["rp"] * (1 - x))
        if iup > worst[0]:
            worst = (iup, x)
    return worst[0], worst[1], rated


def end_voltage():
    """Voltage at the pot's clockwise end with the knob at centre (the wiper is at 0 V)."""
    return point(0.5)[3]


def whole_track():
    return (2 * end_voltage()) ** 2 / VALUES["rp"]


def settle():
    """Knob jumps from centre to 80 % rotation: time for VC_L to reach 90 % of its change. The pot is its
    Thevenin equivalent at 80 %, stepped from 0 V, so the first instants are slightly fast."""
    v = VALUES
    net = circuit(0.5)
    ve, re = 15 * v["rh"] / (v["re"] + v["rh"]), v["re"] * v["rh"] / (v["re"] + v["rh"])
    up, dn = re + 0.2 * v["rp"], re + 0.8 * v["rp"]
    net = net.replace(f"Rup ep w {v['rp'] * 0.5:.6g}\nRdn w en {v['rp'] * 0.5:.6g}\n",
                      f"Vth th 0 PWL(0 0 1m 0 1.001m {ve * (dn - up) / (dn + up):.6g})\nRth th w {up * dn / (up + dn):.6g}\n")
    assert "Vth" in net
    net = net.replace(".end\n", """.tran 20u 120m
.control
run
let tgt=v(vcl)[0]+0.9*(v(vcl)[length(v(vcl))-1]-v(vcl)[0])
meas tran t90 WHEN v(vcl)=tgt RISE=1
meas tran vf FIND v(vcl) AT=119m
.endc
.end
""")
    r = run(net)
    return (r["t90"] - 1.001e-3) * 1e3, r["vf"]


def main():
    out = ["BALANCE control split (decision 227)",
           "  values: pot {rp:.0f}, RE {re:.0f}, RH {rh:.0f}, RL {rl:.0f}, CW {cw:.2g}, RI {ri:.0f}, RA {ra:.0f}, RK {rk:.0f}, RG {rg:.0f}, RF {rf:.0f}, RS {rs1:.0f} + {rs2:.0f}".format(**VALUES),
           "",
           "Law at fader 0 dB, 25 C (rotation: 0 % = fully anticlockwise, 50 % = centre, 100 % = fully clockwise)",
           "  rotation  wiper (V)   L (dB)    R (dB)"]
    for x in (0.0, 0.05, 0.10, 0.20, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.0):
        l, r, vt, _, _ = point(x)
        out.append(f"  {x*100:5.0f} %   {vt:7.2f}   {l:7.1f}   {r:7.1f}")
    out += ["", "Where the cut starts (clockwise from centre, share of the half turn; 300 degrees of rotation in all)",
            "  cut      25 C              60 C"]
    for db in (0.1, 1, 3, 6, 10, 20, 40):
        a, b = rotation_for(db), rotation_for(db, temp=60.0)
        out.append(f"  {db:4} dB   {a*200:5.1f} % ({a*300:4.0f} deg)   {b*200:5.1f} % ({b*300:4.0f} deg)")
    out += ["", "Fader position against the balance (cut of L in dB; the largest change of R in the row in brackets)",
            "  fader     centre   60 %     75 %     90 %    100 %"]
    for name, vc in FADERS:
        cells, rmax = [], 0.0
        for x in (0.5, 0.6, 0.75, 0.9, 1.0):
            l, r, _, _, _ = point(x, vc)
            cells.append(f"{l:7.1f}")
            rmax = max(rmax, abs(r))
        out.append(f"  {name:>7} " + "  ".join(cells) + f"   ({rmax:.2f})")
    out += ["", "Mute (+4.5 V on VC from fader 0 dB) and ducking (SC_ENV -4 V, VC +1.33 V) at centre: VC_L, VC_R"]
    for name, vc in (("mute", 4.5), ("ducking", 1.33)):
        l, r, _, _, _ = point(0.5, vc)
        out.append(f"  {name:<8} {vc - l * MV_PER_DB:.3f} V, {vc - r * MV_PER_DB:.3f} V (VC {vc} V)")
    out += ["", "Symmetry: cut of R anticlockwise minus cut of L clockwise at the same angle (dB, fader 0 dB)"]
    out.append("  " + "  ".join(f"{int(d*100)} %: {point(0.5 - d)[1] - point(0.5 + d)[0]:+.2f}" for d in (0.1, 0.25, 0.4, 0.5)))
    out += ["", "Tolerances (cut of L at 60 / 75 / 90 % rotation, dB)"]
    for name, kw in (("nominal", {}), ("pot +20 %", dict(rp=120e3)), ("pot -20 %", dict(rp=80e3)), ("60 C", dict(temp=60.0)), ("5 C", dict(temp=5.0))):
        out.append(f"  {name:<10} " + "  ".join(f"{point(x, **kw)[0]:7.1f}" for x in (0.6, 0.75, 0.9)))
    out.append("  pot centre off by 3 % of the turn (wiper at 53 %): L {0:.2f} dB, R {1:.2f} dB".format(*point(0.53)[:2]))
    out.append("  pot centre off by 5 % of the turn (wiper at 55 %): L {0:.2f} dB, R {1:.2f} dB".format(*point(0.55)[:2]))
    i, x, rated = track_stress()
    out += ["", "Pot track",
            f"  worst track current {i*1e3:.3f} mA at {x*100:.1f} % rotation; rated {rated*1e3:.3f} mA "
            f"(50 mW over {VALUES['rp']/1e3:.0f} k): {100*(i/rated)**2:.0f} % of the rated power density",
            f"  whole track at centre: {1e3 * whole_track():.1f} mW"]
    i2, x2, rated2 = track_stress(rp=80e3)
    out.append(f"  buffer A1 output current at full turn: {abs(point(1.0)[4])*1e3:.2f} mA")
    out.append(f"  pot at -20 %: {i2*1e3:.3f} mA against {rated2*1e3:.3f} mA rated, {100*(i2/rated2)**2:.0f} %")
    out.append(f"  current from each 15 V rail at centre: {1e3 * (15 - end_voltage()) / VALUES['re']:.2f} mA")
    t90, vf = settle()
    out += ["", "Wiper step, centre to 80 % rotation, fader 0 dB",
            f"  VC_L 0 -> {vf:.3f} V ({-vf / MV_PER_DB:.1f} dB); 90 % after {t90:.1f} ms"]
    text = "\n".join(out)
    print(text)
    (Path(__file__).resolve().parent / "balance-results.txt").write_text(text + "\n")


if __name__ == "__main__":
    main()
