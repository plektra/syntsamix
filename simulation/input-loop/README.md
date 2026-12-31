# Loop from the direct output into the input beside it

Calculated, not simulated or measured (2026-12-31, decision 261): `python3 simulation/input-loop/run.py` writes `results.txt`. The circuit and every assumed value are in the script.

On the input header J1 the direct output DO_L (pin 1) is the neighbour of L+ (pin 3), and DO_R (pin 12) of R− (pin 10). Stray capacitance there closes a loop through the channel, worst at full trim with the filter bypassed.

| Input | Peak loop gain, 5 pF of coupling | L oscillates from about |
|---|---|---|
| nothing in the L socket | −9 dB | 15 pF |
| 3 m cable, far end open | −16 dB | 32 pF |
| source of 1 kΩ | −32 dB | 200 pF |
| nothing in the L socket, switch contacts to AGND (decision 261) | −111 dB | over 1000 pF |

The R side has the same loop gain but the opposite sign (cold leg), so it does not oscillate below 1000 pF. The real coupling is expected at 2 to 5 pF **[estimate, not measured]**.

Not covered: the ladder or the HPF at resonance (more gain at one frequency), coupling to both legs at once (it partly cancels), and the mono normalling's extra load on an empty L pair (it lowers the loop gain).
