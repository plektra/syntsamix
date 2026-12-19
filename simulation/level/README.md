# Level control simulation

`run.py` checks the channel card's fader law and ducking in ngspice (Level sheet; decisions 72, 97, 102) and writes `results.txt`. Run it with `python3 simulation/level/run.py` (needs ngspice on PATH). The superdiodes use the TL072-like model from `simulation/compressor/run.py`; the fader buffer and control summer use an OPA2171-like model (no input limit at V−, output within about 0.45 V of the rails).

## Results

| Check | Result |
|---|---|
| Fader law, +10 to −60 dB (100 % to 14 % of travel) | within 1.2 dB of decision 72 (worst: −41.4 dB at 19 %, design −40 dB) |
| Bottom of the fader | about −102 dB (design −113 dB): the OPA2171 output stops about 0.45 V above −15 V |
| Ducking, SC_ENV −1 V (decision 97) | −10.10 dB at every fader position (15, 50, 75, 100 %; R217 30k, decision 153) |
| Ducking attack, SC_ENV 0 to −4 V | 40.4 dB; 90 % after 23 ms (10 ms time constant of R215 and C224) |

These are simulations with generic models: confirm on the breadboard fader test (`simulation/filter/BREADBOARD.md`).

## BALANCE control split (decision 227, **[proposed]**, not drawn)

`balance.py` simulates the split of the summer's output VC into VC_L and VC_R and writes `balance-results.txt`. Run it with `python3 simulation/level/balance.py`.

Circuit: the BALANCE pot (500 kΩ linear) sits across ±15 V. Its wiper is loaded to AGND by 30 kΩ + 47 kΩ, which bends the law (flat near the centre, fast near the stops), and the tap between the two feeds a follower, so the op amp sees at most ±9.2 V; an inverter gives the other polarity. Per side one 1N4148W and 3.3 kΩ to AGND make a voltage that is 0 V until the knob has left the centre, and a non-inverting amplifier adds 0.40 of it to VC (10 kΩ from VC, 24 kΩ from the diode node, gain 1.37 from 10 kΩ and 24 kΩ + 3.3 kΩ). 220 nF on the wiper smooths it.

| Check | Result |
|---|---|
| Centre | both sides repeat VC exactly (ideal op amps); nothing changes within ±9 % of the half turn (±14°), so a pot whose electrical centre is 3 % of the turn off costs 0.01 dB, 5 % off 0.2 dB |
| Law, one side cut, the other untouched (0.00 dB at every position) | −1 dB at 14 % of the half turn, −3 dB at 20 %, −6 dB at 27 %, −10 dB at 36 %, −20 dB at 52 %, −40 dB at 74 %, −104 dB at the stop (the fader's bottom is about −102 dB) |
| Left against right | identical: 0.00 dB difference at every angle |
| Fader position | the cut holds within 1.5 dB between fader +10 and −40 dB (at 75 % rotation: 18.8 to 17.0 dB) |
| Mute, ducking | pass through unchanged at centre (4.500 V and 1.330 V on both sides) |
| Temperature, 5 to 60 °C | the law moves by at most 1 dB; the flat centre shrinks from ±14° to ±9° at 60 °C |
| Pot tolerance ±20 % | at 75 % rotation 16.0 to 21.5 dB instead of 18.4 dB |
| Pot track | worst current 0.25 mA near the stop against 0.32 mA rated (50 mW, B taper): 64 % of the rated power density; 1.8 mW in the whole track |
| Wiper step, centre to 80 % | 90 % after 22 ms |

Not in the model: op-amp offsets and resistor tolerances. The L/R match at centre is the difference of the two side amplifiers' offsets times 1.37 at 33 mV per dB (OPA2171, 1.8 mV maximum each: 0.15 dB worst case; a TL072 at 10 mV maximum: 0.8 dB), plus the 1 % resistor ratios times VC: nothing at fader 0 dB, up to about 0.3 dB at −40 dB.

Rejected on the way: the diode mixed straight into a follower's input (two fewer resistors per side). Its knee followed VC: the cut at 60 % rotation went from 4 dB to nothing between fader 0 and −20 dB, and both sides lost 0.5 dB at the top of the fader. A 100 kΩ pot (the CV AMT type) with the same load stays inside its track rating but the load is then light against the track, and the law steepens to 7.6 dB at 60 % rotation; a heavier load for the same curve would overload the track near the stop.
