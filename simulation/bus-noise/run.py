#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Noise of the master's virtual-earth bus summers against the channel count (calculated, not simulated).

Circuit (master Bus sheet, `hardware/master/scripts/bus_build.py`): NE5532, 22 kΩ ∥ 100 pF feedback.
Every channel drives each bus through 22 kΩ (decision 74) plus a CD4052B at the bus end (rON about 200 Ω
typical, decision 183). MAIN also takes three fixed master feeds through 22 kΩ: both AUX returns (R234 and
its twin) and the compressor mix (R412). Worst case: every channel assigned to MAIN. AUX buses take the
channels only. CUE and SC do not grow with the channel count: a released PFL or SC send grounds its
resistor at the channel (decision 183).

Counted: op-amp voltage noise times the noise gain, thermal noise of the input and feedback resistors,
op-amp current noise into the feedback resistor. White noise, 20 Hz to 20 kHz, 300 K; A-weighting by
integrating the IEC A curve. NE5532 figures are typical values at 1 kHz recalled from TI's datasheet,
not rechecked. Not counted: each channel's own idle output noise on the bus, the stages after the summer,
1/f noise, the 100 pF feedback pole (72 kHz).
"""
import math

K, T = 1.380649e-23, 300.0
EN, IN = 5e-9, 0.7e-12            # NE5532 typical, V/rtHz and A/rtHz
RF = 22e3                          # summer feedback
RIN = 22e3 + 200                   # bus resistor + CD4052B rON
MASTER_FEEDS = 3                   # AUX return 1 and 2, compressor mix (MAIN only)


def a_weight(f):
    f2 = f * f
    ra = 12194**2 * f2 * f2 / ((f2 + 20.6**2) * math.sqrt((f2 + 107.7**2) * (f2 + 737.9**2)) * (f2 + 12194**2))
    return ra / 0.7943282347       # 0 dB at 1 kHz


def bandwidths():
    fs = [20 * 1000 ** (i / 4000) for i in range(4001)]
    bw_a = sum(a_weight(fs[i]) ** 2 * (fs[i + 1] - fs[i]) for i in range(4000))
    return 20e3 - 20, bw_a


def dbu(v):
    return 20 * math.log10(v / 0.7746)


def summer(n):
    """Output noise density of a summer with n inputs of RIN."""
    ng = 1 + RF / (RIN / n)
    v_in = math.sqrt(4 * K * T * RIN) * RF / RIN * math.sqrt(n)
    v_f = math.sqrt(4 * K * T * RF)
    return ng, math.sqrt((EN * ng) ** 2 + v_in ** 2 + v_f ** 2 + (IN * RF) ** 2)


def main():
    bw, bw_a = bandwidths()
    print(f"A-weighted equivalent bandwidth {bw_a:.0f} Hz (flat {bw:.0f} Hz)")
    print("bus   channels  inputs  noise gain  nV/rtHz  flat dBu  A dBu  SNR at +4 dBu (A)")
    for bus, extra in (("MAIN", MASTER_FEEDS), ("AUX", 0)):
        for ch in (4, 8, 16):
            n = ch + extra
            ng, d = summer(n)
            a = dbu(d * math.sqrt(bw_a))
            print(f"{bus:5s} {ch:8d} {n:7d} {ng:11.1f} {d * 1e9:8.1f} {dbu(d * math.sqrt(bw)):9.1f} {a:6.1f} {4 - a:8.0f} dB")


if __name__ == "__main__":
    main()
