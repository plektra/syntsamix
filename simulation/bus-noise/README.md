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

Open: each channel's idle output noise on the bus with the fader down (also about +3 dB per doubling), the stages after the summer, and the NE5532 figures against the datasheet.
