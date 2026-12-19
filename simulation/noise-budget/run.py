#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""System noise budget: line input to main output, 4 / 8 / 16 channels (calculated, not simulated).

Writes the table in results.txt. Everything is referred to the internal level at MAIN_L/R_OUT (before the DRV135's
+6 dB), A-weighted, per side; SNR is against +4 dBu there. Master fader at 0 dB.

Path (drawn schematics): TL072 receiver at 1/2 (10k legs, decision 143); NE5532 trim stage (3k9 in, set to +6 dB
so a +4 dBu line source gives +4 dBu inside); bypass switch or ladder; SSI2162 with 10k in and out; unity NE5532
inverter; 22k bus resistor; NE5532 summer; SSI2162 at 10k with its I-V stage; DRV135.

Sources, all typical: NE5532 5 nV, 0.7 pA (TI SLOS075K); TL072 15 nV (ST DocID2298 Rev 8; the fitted TL072CDT);
SSI2162 class AB -99 dBu at unity gain with 10k, 20 Hz to 20 kHz unweighted, I-V op amp included (Rev 1.2, p. 2);
DRV135 -98 dBu at its output, 20 kHz (TI SBOS094B, p. 5); ladder -89 dBu A per engaged channel at hot drive,
derived from the SSI2144's 92 dB dynamic range and the simulated 1 % THD point (../filter/README.md).
Assumed, no maker figure: the SSI2162's noise at full attenuation (bounded: none, or the same as at unity), and
at gain (its unity noise rises with the gain). White noise; a flat figure is turned into A by the bandwidth ratio.
Not counted: hum, supply noise, 1/f, crosstalk, the sources' own noise, an open AUX return (about one channel more).
"""
import importlib.util, math
from pathlib import Path
_s = importlib.util.spec_from_file_location("bus", Path(__file__).resolve().parent.parent / "bus-noise" / "run.py")
bus = importlib.util.module_from_spec(_s); _s.loader.exec_module(bus)
BW, BWA = bus.bandwidths()
KT4 = 4 * bus.K * bus.T
E5532, I5532, E072 = bus.EN, bus.IN, 15e-9
rss = lambda *x: math.sqrt(sum(v * v for v in x))
flat = lambda dbu: 0.7746 * 10 ** (dbu / 20) / math.sqrt(BW)      # dBu over 20 kHz -> V/rtHz
awt = lambda dbu: 0.7746 * 10 ** (dbu / 20) / math.sqrt(BWA)      # dBu A -> V/rtHz
A = lambda d: bus.dbu(d * math.sqrt(BWA))
db = lambda g: 10 ** (g / 20)

VCA, DRV, LADDER = flat(-99), flat(-98) / 2, awt(-89)             # DRV135 referred to its input (gain 2)
RECEIVER = rss(1.5 * E072, math.sqrt(KT4 * (10e3 + 20e3 * 0.25 + 20e3 / 3 * 2.25)))


def trim(g):
    rf = 3.9e3 * g
    return rss(RECEIVER * g, (1 + g) * E5532, math.sqrt(KT4 * (rf + 3.9e3 * g * g)), I5532 * rf)


INV = rss(2 * E5532, math.sqrt(2 * KT4 * 10e3), I5532 * 10e3)
IV_INV_TL = rss(E072, math.sqrt(KT4 * 10e3), 2 * E072, math.sqrt(2 * KT4 * 10e3))   # idle AUX return (TL072s)


def channel(mode, g=2):
    if mode == "idle":  return bus.idle_channel()
    if mode == "idle+": return rss(VCA, INV)                       # VCA as noisy as at unity
    return rss(trim(g), VCA, INV, LADDER if mode == "ladder" else 0)


def comp_feed(n, mode, makeup):
    """Compressor fully wet, no gain reduction: COMP summer and its channels, then the VCA at the makeup gain."""
    s = rss(bus.summer(max(n, 1))[1], channel(mode) * math.sqrt(n))
    return rss(s * db(makeup), VCA * db(makeup), E072)


def main_out(n_main, mode, n_comp=0, cmode="idle", makeup=0):
    s = bus.summer(n_main + 3)[1]
    return rss(s, channel(mode) * math.sqrt(n_main), IV_INV_TL * math.sqrt(2), comp_feed(n_comp, cmode, makeup), VCA, DRV)


def main():
    show = lambda t, d: print(f"{t:66s}{A(d):8.1f}{4 - A(d):7.0f} dB")
    print("Stages, each referred to the internal level                          dBu A  SNR at +4 dBu")
    show("receiver and trim, +4 dBu line source (trim +6 dB)", trim(2))
    show("receiver and trim, trim at its maximum (+28 dB)", trim(db(28.3)))
    show("SSI2162 stage at unity", VCA); show("inverter", INV)
    show("one channel, filter bypassed, fader at 0 dB", channel("bypass"))
    show("one channel, ladder engaged, fader at 0 dB", channel("ladder"))
    show("DRV135, referred to its input", DRV)
    print()
    print("Main output, everything included")
    for n in (4, 8, 16):
        show(f"{n:2d} ch, every fader down (VCA silent when off: lower bound)", main_out(n, "idle"))
        show(f"{n:2d} ch, every fader down (VCA as noisy as at unity: upper bound)", main_out(n, "idle+"))
        show(f"{n:2d} ch open at 0 dB, filters bypassed", main_out(n, "bypass"))
        show(f"{n:2d} ch open at 0 dB, every ladder engaged", main_out(n, "ladder"))
    print()
    print("Compressor fully wet, silence (no gain reduction), makeup lifts the COMP bus; 4 channels on COMP")
    for n in (4, 16):
        for m in (0, 10, 22):
            show(f"{n:2d} ch open, ladders engaged, 4 of them on COMP, makeup +{m} dB", main_out(n - 4, "ladder", 4, "ladder", m))
    print()
    d = channel("bypass")
    print(f"dynamic range, one channel, filter bypassed, A: {14 - A(d):.0f} dB to the soft-clip onset (+14 dBu), "
          f"{20 - A(d):.0f} dB to the internal maximum (+20 dBu)")
    for n in (4, 8, 16):
        d = main_out(n, "bypass"); print(f"main output, {n:2d} channels open, filters bypassed: {14 - A(d):.0f} dB to the soft-clip onset")


if __name__ == "__main__":
    main()
