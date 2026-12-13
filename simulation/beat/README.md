# Beat LED simulation

`run.py` checks the master card's beat LED on the cue bus (Headphones sheet, decisions 216 and 221) in ngspice and prints the results in `results.txt`. Run it with `python3 simulation/beat/run.py` (needs ngspice on PATH, about two minutes). It reuses the TL072-like op-amp model from `simulation/compressor/run.py`.

Each case plays two tones a small interval apart into both cue sides and counts the LED's flashes: the count must equal the beat rate, with no short extra pulses.

## Circuit

One TL072 (U753). Half A sums CUE_L_SUM and CUE_R_SUM through 22 kΩ each and is an inverting half-wave precision rectifier; its feedback is 47 kΩ with 1 µF across it, so it already averages (3.4 Hz). Two passive sections follow (47 kΩ / 1 µF, 220 kΩ / 220 nF), then 1 µF into 1 MΩ (0.16 Hz) removes the DC, so the detector does not depend on the cue level. Half B is a comparator with ±29 mV of hysteresis (100 kΩ / 220 Ω). An MMBT3904 switches the LED from +5 V (1 kΩ) to PGND, with 100 nF from collector to base for soft edges; a second MMBT3904 holds it off while PFL_ACT is high.

## Results

| Check | Result |
|---|---|
| 440 + 441 Hz at +4 dBu, sine and sawtooth | 1 flash per second, as the beat rate |
| Beat rates | 0.2 Hz to 8 Hz counted correctly at +4 dBu; 5 Hz at −10 dBu |
| Unequal levels (+4 and −8 dBu), one cue side only | correct |
| Bass: 40 + 40.5 Hz and 30 + 30.25 Hz at +4 dBu, 40 + 40.5 Hz at +18 dBu (cue amplifier clipping) | correct, no extra pulses |
| Level range, 440 + 441 Hz | correct from −26 dBu to +18 dBu per tone; nothing at −32 dBu (below the hysteresis) |
| One note alone (no beat) | the LED holds its state: ripple ±22 mV for 30 Hz at +18 dBu, the worst case, against ±29 mV of hysteresis; ±8 mV for a 40 Hz sawtooth |
| PFL_ACT high | LED off (0.4 µA) |
| LED current | about 2 mA, edges 1 to 2 ms |

How the values came about: with two poles near 5 Hz and no capacitor on the rectifier, a hot bass note (30 to 40 Hz at +18 dBu) made the LED chatter, because the ripple grows with the level and the hysteresis does not. The third pole on the rectifier itself costs one capacitor and no op amp. A full-wave rectifier (one more op amp half) was simulated for comparison and is not needed.

Limits to know: after PFL is pressed or a level changes, the 1 MΩ / 1 µF coupling needs a few seconds to settle before slow, weak beats show. At unison, or with one note alone, the LED stays as it was, lit or dark. Fast beats fade with level (8 Hz needs about +4 dBu). Drums or a full mix on the cue bus make it flicker with the music.

These are simulations with generic models: confirm on the breadboard with real synth sounds before layout (`hardware/master/CHECKLISTS.md`).
