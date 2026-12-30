# Cutoff summer clamp

DC model of the channel card's cutoff summer U107A (filter sheet) with the back-to-back zener clamp D184/D185 of decision 165 and the V/OCT trimmer in the ladder branch (decision 230). Run `python3 simulation/cutoff/run.py`; it writes `results.txt`.

## Why

The SSI2144 datasheet (Rev 3.0, p2) specifies the frequency pin from −120 to +150 mV and gives no absolute maximum for it; above about +175 mV the ladder current falls below the output amplifier's bias, the filter passes nothing and recovers only at about +135 mV, possibly with a thump (p5). Unclamped, the summer swings to about ±13.5 V, which with the 100k / 1k divider and the offset trim reaches about ±165 mV at the pin: past the specified range on both sides and about 10 mV from the dropout. Adding a CV to the pot (and chaining channels, decision 165) makes that easy to reach.

## Model

Total cutoff control (pot plus CV, in CV volts) into 100k; fixed 192k feedback; 22p; two BZT52 zeners back to back across the feedback; TL072-like op amp (as `compressor/run.py`); RV182 as a 0 to 10k rheostat into both sides' 91k / 1k dividers, set for a −18 / −19 / −20 mV/oct chip or at its end, each side with its 1M offset trim (decision 256; 470k before) at its end, about ±15 mV. Before decision 230 RV182 was part of the feedback (182k to 202k) and the dividers were 100k / 1k. Zener voltages from the hongjiacheng BZT52 datasheet Rev 2.1 (at 5 mA); the knee below 0.5 mA is not specified, so the breakdown emission coefficient NBV is swept over 2, 4 and 6.

## Outcome

| Zener | Worst error inside the pot range | FCV clamp | Pin extremes, V/OCT trimmed for −18 to −20 mV/oct, OFFSET at its end | Both trimmers at their ends |
|---|---|---|---|---|
| none | — | ±13.5 V | up to ±146 mV before the offset trim at the trimmer's end | |
| C9V1 | up to 0.75 oct | ±8.7-10.0 V | ±96-119 mV | ±123 mV |
| C10 | up to 0.37 oct | ±9.5-10.9 V | ±104-129 mV | ±133 mV |
| **C11 (chosen)** | **≤ 0.015 oct typical knee; 0.062 oct in the worst corner** | **±10.5-12.0 V** | **±113-139.4 mV** | **±144.7 mV** |

With C11 the pin stays inside the specified +150 mV at every setting of both trimmers (decision 256; with the former 470k offset resistors it reached 161.3 mV). In the corners above about +135 mV, the datasheet's recovery level, it still keeps about 30 mV to the dropout, so the filter cannot shut off. A chip that needs no more than the datasheet's ±10 mV of offset trim stays about 5 mV lower. The high-cutoff side may reach about 20 mV past −120 mV (25 mV with both trimmers at their ends), where the datasheet describes no failure, only the end of its guaranteed control current. Breadboard test 13 (`filter/BREADBOARD.md`) checks the real knee, the dropout and the recovery.

Trim range 17.08 to 20.80 mV/oct; the two measured chips (19.6 and 19.9 mV/oct) need 2.9k and 2.2k. One OFFSET trimmer moves its own pin by ±14.9 mV and the other side by 0.03 mV over its whole range. CV OUT (R191 2k) is 0.998 V/oct into 50k and 1.008 into 100k.
