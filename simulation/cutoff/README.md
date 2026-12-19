# Cutoff summer clamp

DC model of the channel card's cutoff summer U107A (filter sheet) with the back-to-back zener clamp D184/D185 of decision 165 and the V/OCT trimmer in the ladder branch (decision 230). Run `python3 simulation/cutoff/run.py`; it writes `results.txt`.

## Why

The SSI2144 datasheet (Rev 3.0, p2) specifies the frequency pin from −120 to +150 mV and gives no absolute maximum for it; above about +175 mV the ladder current falls below the output amplifier's bias, the filter passes nothing and recovers only at about +135 mV, possibly with a thump (p5). Unclamped, the summer swings to about ±13.5 V, which with the 100k / 1k divider and the offset trim reaches about ±165 mV at the pin: past the specified range on both sides and about 10 mV from the dropout. Adding a CV to the pot (and chaining channels, decision 165) makes that easy to reach.

## Model

Total cutoff control (pot plus CV, in CV volts) into 100k; fixed 192k feedback; 22p; two BZT52 zeners back to back across the feedback; TL072-like op amp (as `compressor/run.py`); RV182 as a 0 to 10k rheostat into both sides' 91k / 1k dividers, set for a −18 / −19 / −20 mV/oct chip or at its end, each side with its 470k offset trim at ±10 mV. Before decision 230 RV182 was part of the feedback (182k to 202k) and the dividers were 100k / 1k. Zener voltages from the hongjiacheng BZT52 datasheet Rev 2.1 (at 5 mA); the knee below 0.5 mA is not specified, so the breakdown emission coefficient NBV is swept over 2, 4 and 6.

## Outcome

| Zener | Worst error inside the pot range | FCV clamp | Pin extremes, trimmed for −18 to −20 mV/oct (trim ±10 mV) | Trimmer at its end |
|---|---|---|---|---|
| none | — | ±13.5 V | up to ±146 mV before the offset trim at the trimmer's end | |
| C9V1 | up to 0.75 oct | ±8.7-10.0 V | ±91-114 mV | ±118 mV |
| C10 | up to 0.37 oct | ±9.5-10.9 V | ±99-124 mV | ±128 mV |
| **C11 (chosen)** | **≤ 0.015 oct typical knee; 0.062 oct in the worst corner** | **±10.5-12.0 V** | **±108-134.5 mV** | **±139.6 mV** |

With C11 a trimmed card stays below the +135 mV recovery level, by only 0.5 mV in the corner that stacks the highest zener, the sharpest knee, the full offset trim and a −20 mV/oct chip. With the trimmer at its end it can pass recovery by about 5 mV but keeps about 35 mV to the dropout, so the filter cannot shut off. The high-cutoff side may reach about 15 mV past −120 mV (20 mV at the trimmer's end), where the datasheet describes no failure, only the end of its guaranteed control current. Breadboard test 13 (`filter/BREADBOARD.md`) checks the real knee, the dropout and the recovery.

Trim range 17.06 to 20.77 mV/oct; the two measured chips (19.6 and 19.9 mV/oct) need 2.9k and 2.1k. One OFFSET trimmer moves the other side by 0.02 mV over its whole range. CV OUT (R191 2k) is 0.998 V/oct into 50k and 1.008 into 100k.
