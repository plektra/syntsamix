#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""What the supply decoupling between AGND and PGND puts on the MAIN bus (decision 259; calculated, not simulated in ngspice).

On a channel card +5 V returns to PGND (U503, C512), its 100 nF capacitors at the
switches to AGND; C410/C411 go from +15 V (AGND) to PGND (as drawn 2026-12-30), so the grounds are joined for AC away from the star point.
Nodal solution of both ground paths from the star point to every card. A card's
AGND offset reaches the bus at gain 1 (22k into 22k); the offsets are added with
their phase. Needs numpy; writes results.txt.
"""
from pathlib import Path
import numpy as np

# Assumed, not measured:
R_WIRE = 0.23     # ohm per metre, one 28 AWG conductor
L_BUNDLE = 0.8e-6 # H per metre, power ribbon's ground conductors; a quarter of it for the audio ribbon's 17
SEG = 0.042       # m of cable per card (decision 242)
FEED_A = 0.15     # m, master to the first card, audio ribbon
FEED_P = 0.35     # m, power board to the first card; chain 2 adds the same again
MASTER_P = 0.35   # m, power board to the master (star point)
R_PGND = 1.0      # ohm, PGND track on the card (layout_report.py: at most 1.0)
R_5V = 1.2        # ohm, +5 V track (layout_report.py)
Z_REG = 0.5       # ohm, 78L05 with C512
C_ESD = 4.4e-9    # F, two 2.2 nF (decision 212)
C_REG = 100e-9    # F, C511 at the 78L05 input
R_DROP = 300      # ohm, R506 + R507 (decision 193)
GROUP = 8         # cards per power section (decision 175)

# (+5 V to AGND, +15 V to PGND, resistor ahead of the +5 V capacitors) per card
CASES = [((0.6e-6, 0.2e-6, 0), "as drawn 2026-12-30"), ((0.6e-6, 1e-12, 1000), "decision 259"),
         ((0.06e-6, 0.02e-6, 0), "all eight 10 nF")]


def bus_offset(cards, f, caps, sources):
    c_dec, c_15, r_iso = caps
    w = 2j * np.pi * f
    index, branches = {}, []

    def node(name):
        return index.setdefault(name, len(index))

    def branch(a, b, z):
        branches.append((node(a), None if b is None else node(b), z))

    pgnd = lambda metres: metres * (R_WIRE / 4 + w * L_BUNDLE)
    agnd = lambda metres: metres * (R_WIRE / 17 + w * L_BUNDLE / 4)
    branch("PB", None, pgnd(MASTER_P))
    for i in range(cards):
        branch(f"A{i}", f"A{i-1}" if i else None, agnd(SEG if i else FEED_A))
        if i % GROUP:
            branch(f"P{i}", f"P{i-1}", pgnd(SEG))
        else:
            branch(f"P{i}", "PB", pgnd(FEED_P * (1 if i < GROUP else 2)))
        branch(f"Q{i}", f"P{i}", R_PGND)
        branch(f"V{i}", f"Q{i}", Z_REG)
        branch(f"V{i}", f"A{i}", R_5V + r_iso + 1 / (w * c_dec))
        branch(f"P{i}", f"A{i}", 1 / (w * C_ESD))
        branch(f"Q{i}", f"A{i}", 1 / (w * c_15))              # C410, C411 (+15 V is AGND for AC)
        branch(f"Q{i}", f"A{i}", R_DROP + 1 / (w * C_REG))    # C511 behind R506/R507
    y = np.zeros((len(index),) * 2, complex)
    for a, b, z in branches:
        y[a, a] += 1 / z
        if b is not None:
            y[b, b] += 1 / z
            y[a, b] -= 1 / z
            y[b, a] -= 1 / z
    current = np.zeros(len(index), complex)
    for name, amps in sources:
        current[index[name]] += amps
    v = np.linalg.solve(y, current)
    return abs(sum(v[index[f"A{i}"]] for i in range(cards)))


def dbu(volts):
    return 20 * np.log10(max(volts, 1e-15) / 0.7746)


def led(cards, c_dec):
    """2 mA peak to peak, 100 Hz square on every card, uncorrelated, 100 Hz to 20 kHz."""
    power = 0
    for i in range(cards):
        for n in range(1, 200, 2):
            amps = 2e-3 * 2 / np.pi / n / np.sqrt(2)
            power += bus_offset(cards, 100 * n, c_dec, [(f"Q{i}", amps)]) ** 2
    return dbu(power ** 0.5)


def main():
    out = ["MAIN bus, dBu; capacitors per card: " + " | ".join(n for _, n in CASES)]
    rows = [("One meter LED switching at 100 Hz on every card", led)]
    for f in (100, 1000, 10000):
        rows.append((f"70 mA rms headphone current, {f} Hz",
                     lambda n, c, f=f: dbu(bus_offset(n, f, c, [("PB", 0.07)]))))
    for title, fn in rows:
        out.append(title)
        for cards in (4, 8, 16):
            out.append(f"  {cards:2d} cards " + " ".join(f"{fn(cards, c):8.1f}" for c, _ in CASES))
    text = "\n".join(out) + "\n"
    Path(__file__).with_name("results.txt").write_text(text)
    print(text)


main()
