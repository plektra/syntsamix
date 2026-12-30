# Master bus summer: response and stability

`run.py` simulates one of the master's virtual-earth bus summers in ngspice and writes the 20 kHz loss, the loop's phase margin and the step overshoot for four feedback capacitors. Run it with `python3 simulation/bus-response/run.py > simulation/bus-response/results.txt` (needs ngspice on PATH). It belongs to decision 258.

## Results

22 kΩ feedback, worst case over the resistive load on the bus (none, or 19 inputs):

| Capacitor | 20 kHz loss, ideal op amp | NE5532 phase margin at 1 nF / 3 nF | TL072 (SC bus) at 1 nF / 3 nF |
|---|---|---|---|
| 100 pF (until 2026-12-30) | 0.32 dB | 81° / 76° | 72° / 57° |
| **47 pF (decision 258, drawn)** | **0.07 dB** | **70° / 51°** | **48° / 30°** |
| 33 pF | 0.04 dB | 58° / 38° | 36° / 22° |
| 22 pF | 0.02 dB | 43° / 26° | 25° / 15° |

## Limits

The bus capacitance is not measured, so it is swept. The op amp's second pole is a pessimistic guess, not a datasheet figure. Not covered: the ribbon as a distributed line, slew rate, and the stages before and after the summer. Check on the first assembled system: a step or square wave on each bus with all cards fitted.
