# Bus summer noise against the channel count

Calculated, not simulated (2026-12-18): `run.py` writes `results.txt`. The circuit, what is counted and what is not are in the script's docstring.

Each MAIN or AUX summer's noise gain is about one plus the number of 22 kΩ inputs on its node, so its output noise rises about 3 dB per doubling of the channel count. Worst case, every channel on MAIN:

| Channels | MAIN, A-weighted | SNR at +4 dBu |
|---|---|---|
| 4 | −100.1 dBu | 104 dB |
| 8 | −97.7 dBu | 102 dB |
| 16 | −94.4 dBu | 98 dB |

- The engaged ladder filter's own floor is about −89 dBu A-weighted per channel at hot drive (`../filter/README.md`). With 16 channels open at unity those sum to about −77 dBu, 17 dB above the summer: the filters set the floor, not the bus. With every fader down the summer's figure is what remains.
- CUE and SC do not grow with the channel count: decision 183 grounds a released PFL or SC-send resistor at the channel.
- 10 kΩ bus resistors would gain only about 1 to 2 dB at 16 channels (the op amp's voltage noise times the noise gain stays) and would double every channel driver's load: 22 kΩ stays.

## With every channel idle (added 2026-12-18)

An idle channel (fader down or muted) still puts its I-V stage and unity inverter on the bus: about 26.8 nV/√Hz, −108.2 dBu A-weighted per channel. Summed over the channels it sits about 2 dB below the summer's own noise, so the two together:

| Channels | MAIN total, A-weighted | SNR at +4 dBu | AUX total (pots up, post-fader) |
|---|---|---|---|
| 4 | −98.1 dBu | 102 dB | −99.4 dBu |
| 8 | −95.4 dBu | 99 dB | −96.4 dBu |
| 16 | −92.3 dBu | 96 dB | −92.9 dBu |

This is the MAIN bus's floor with every fader down, before the master's own stages. Still about 15 dB below what 16 engaged ladders at unity add.

Open: the SSI2162's own output noise at full attenuation (datasheet figure not looked up), the idle noise of the three master feeds (AUX returns, compressor mix), and the stages after the summer. The NE5532 figures were checked on 2026-12-18 against TI SLOS075K (December 2025): 5 nV/√Hz and 0.7 pA/√Hz typical at 1 kHz, as used; no maximum is given, so the results are typical values.
