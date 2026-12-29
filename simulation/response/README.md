# Channel frequency response

`run.py` sweeps one side of the channel card from the input header to the post-fader node in ngspice and writes `results.txt`. Run it with `python3 simulation/response/run.py` (needs ngspice on PATH). It belongs to decision 249 and to the validator's finding MAJOR 1 (`docs/reviews/2026-12-28-channel-card.md`): SPEC section 5 asks for 20 Hz to 20 kHz within ±0.5 dB with the filter bypassed.

## Model

Receiver (10k legs, 220 pF RFI capacitors, gain ½), input coupling pair into R5 3k9, trim stage with C7 across its feedback (R7 820 Ω plus the pot, 0 to 100k), low-cut off, coupling pair to the FAC node with its loads (R101 and R601 10k to virtual earths), bypass switch or a flat ladder with its own output pair, R121 100k, coupling pair into R201 10k, VCA at unity, R203 with C203 100 pF, inverter. A back-to-back pair is half of one capacitor. One-pole op amps (NE5532 10 MHz, TL072 3 MHz), DG413 at 35 Ω. Small signal only: the soft clip is left out. The master card is not in it.

## Results

Level relative to 1 kHz, filter bypassed, worst trim setting:

| Values | 20 Hz | 20 Hz, capacitors −20 % | 20 kHz, full trim | 20 kHz, pot +20 % |
|---|---|---|---|---|
| 10 µF pairs, C7 56 pF (until 2026-12-29) | −1.86 dB | −2.75 dB | −2.13 dB | −2.77 dB |
| 22 µF pairs, C7 22 pF (first candidate) | −0.42 dB | −0.64 dB | −0.60 dB | −0.78 dB |
| **47 µF pairs, C7 10 pF (decision 249, drawn)** | **−0.09 dB** | **−0.15 dB** | **−0.29 dB** | **−0.34 dB** |

With the ladder engaged (taken as flat) the low end is better still, since the FAC node then sees 5k instead of about 3.2k: −1.19 dB before, −0.06 dB now. At 20 kHz 0.15 dB is lost at any trim setting in the receiver's RFI capacitors and in C203.

The first row agrees with the validator's hand calculation (−1.9 dB and −1.8 dB).

## Not covered

The real capacitors' tolerance and ageing beyond −20 % (at half capacitance the drawn values give −0.37 dB at 20 Hz), the ladder's own response, the master card, and distortion in the electrolytics. A sweep at minimum and full trim on the first card checks it (`hardware/channel-card/CHECKLISTS.md`).
