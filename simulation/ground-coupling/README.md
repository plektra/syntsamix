# Ground coupling through the supply decoupling

Calculated, not simulated or measured (2026-12-30, decision 259): `run.py` writes `results.txt`. The circuit and every assumed value are in the script.

On the channel card as routed on 2026-12-30, eight 100 nF capacitors join the two grounds for AC, not only the master's star point: six from +5 V (which returns to PGND) to AGND at the switch chips, and C410/C411 from +15 V (referred to AGND) to PGND. Decision 259 puts one resistor of about 1 kΩ ahead of the six and returns the two to AGND. C511 behind 300 Ω is in every case.

| Source, level on MAIN | Card | 4 cards | 8 cards | 16 cards |
|---|---|---|---|---|
| 70 mA rms of headphone current, 1 kHz | as routed | −128 dBu | −113 dBu | −98 dBu |
| | decision 259 | −140 dBu | −126 dBu | −110 dBu |
| 70 mA rms of headphone current, 10 kHz | as routed | −103 dBu | −89 dBu | −73 dBu |
| | decision 259 | −126 dBu | −111 dBu | −96 dBu |
| Bus noise, faders down, A-weighted (`../bus-noise/`) | | −98 dBu | −95 dBu | −92 dBu |

- As routed, loud high frequencies in the headphones can rise above the noise from 8 cards. With decision 259 everything stays below it.
- Not counted: converter ripple at 400 kHz, and crosstalk by any other path. Cable resistance, inductance and lengths are assumptions; the check is at the prototype's bring-up (`hardware/channel-card/CHECKLISTS.md`).
