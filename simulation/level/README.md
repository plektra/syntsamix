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

## BALANCE control split (decision 227, circuit confirmed, and values for the 100 kΩ pot confirmed, drawn 2026-12-19)

`balance.py` simulates the split of the summer's output VC into VC_L and VC_R and writes `balance-results.txt`. Run it with `python3 simulation/level/balance.py`.

Circuit: the BALANCE pot (100 kΩ linear, centre detent, SX-POT-018) gets about ±5.6 V at its ends from 22 kΩ / 13 kΩ dividers on the ±15 V rails. 5.6 kΩ from its wiper to AGND bends the law (flat near the centre, fast near the stops); 47 kΩ and 220 nF smooth it. A buffer with a gain of 4.6 (36 kΩ / 10 kΩ) and an inverter give both polarities, up to ±9.4 V. Per side one 1N4148W and 3.3 kΩ to AGND make a voltage that is 0 V until the knob has left the centre, and a non-inverting amplifier adds 0.40 of it to VC (10 kΩ from VC, 24 kΩ from the diode node, gain 1.37 from 10 kΩ and 24 kΩ + 3.3 kΩ).

| Check | Result |
|---|---|
| Centre | both sides repeat VC exactly (ideal op amps); nothing changes within ±9 % of the half turn (±14°) |
| Law, one side cut, the other untouched (0.00 dB at every position) | −1 dB at 14 % of the half turn, −3 dB at 20 %, −6 dB at 27 %, −10 dB at 35 %, −20 dB at 52 %, −40 dB at 73 %, −106 dB at the stop (the fader's bottom is about −102 dB) |
| Left against right | identical at every angle |
| Fader position | the cut holds within 2 dB between fader +10 and −40 dB (at 75 % rotation: 19.3 to 17.5 dB) |
| Mute, ducking | pass through unchanged at centre |
| Temperature, 5 to 60 °C | the law moves by at most 1 dB; the flat centre shrinks from ±14° to ±9° at 60 °C |
| Pot tolerance ±20 % | at 75 % rotation 16.6 to 21.6 dB instead of 18.9 dB |
| Electrical centre off (share of the whole turn) | 3 %: 0.01 dB on one side; 5 %: 0.2 dB; 6 %: 0.5 dB; 8 %: 1.7 dB; 10 % (Alpha's limit, 40 to 60 % of the track at the detent): 3.2 dB. Pots are measured before soldering |
| Rails 4 % apart each way | 0.00 dB at centre; 0.26 dB together with a centre 3 % off |
| Pot track | worst current 0.43 mA near the stop against 0.71 mA rated (50 mW, B taper): 37 % of the rated power density |
| Wiper step, centre to 80 % | 90 % after 28 ms |

Not in the model: op-amp offsets, resistor tolerances and the real pot's dead ends (about 6 % of the travel each). The L/R match at centre is the difference of the two side amplifiers' offsets times 1.37 at 33 mV per dB (OPA2171, 1.8 mV maximum each: 0.15 dB worst case; a TL072 at 10 mV maximum: 0.8 dB), plus the 1 % resistor ratios times VC: nothing at fader 0 dB, up to about 0.3 dB at −40 dB.

Rejected on the way: the diode mixed straight into a follower's input (two fewer resistors per side). Its knee followed VC: the cut at 60 % rotation went from 4 dB to nothing between fader 0 and −20 dB, and both sides lost 0.5 dB at the top of the fader. The first version had a 500 kΩ pot straight across ±15 V (same law, six fewer passives), but no such pot with a centre detent was found.
