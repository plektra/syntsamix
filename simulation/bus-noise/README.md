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

## Against commercial mixers (2026-12-18)

Makers usually quote unweighted noise (20 Hz to 20 kHz or 22 kHz); for white noise that reads about 2 dB worse than the A-weighted figures above, so ours are converted back here. Ours stop at the summer: the master's VCA, I-V and output drivers are not counted. The commercial figures come from retailer and maker listings found by web search, not from the makers' full spec tables; measurement conditions differ.

| Mixer | Condition | Noise |
|---|---|---|
| This design, 4 channels | every fader down, master at unity | about −96 dBu |
| This design, 8 channels | same | about −93 dBu |
| This design, 16 channels | same | about −90 dBu |
| Mackie 1202VLZ4 (12 channels) | main at unity, channel gains down | −86.5 dBu |
| Mackie 1202VLZ4 | main and channel gains at unity | −84.5 dBu |
| Allen & Heath Xone:92 (analog club DJ mixer) | mix noise | about −88 dBu (retailer listings disagree) |
| Pioneer DJM-900NXS2 (digital DJ mixer) | line S/N | 105 dB (conditions not stated) |
| This design, ladders engaged at unity | 4 / 16 channels at about −89 dBu A each | about −81 / −75 dBu |

- The bus alone with every fader down is quieter than these analog mixers, by about 4 dB at 16 channels against the 12-channel Mackie. **Corrected 2026-12-19:** with the master's VCA and output driver counted (`../noise-budget/`), 16 channels with the faders down give about −85 to −89 dBu unweighted, about level with the Mackie, not quieter.
- With the ladders engaged at unity the mixer sits at Mackie and Xone level for a few channels and a few dB above them at 16: the SSI2144's dynamic range (92 dB A) sets the floor. Decision 135 keeps the ladder on every channel; a bypassed channel is far quieter.
- No analog mixer of VCAs and filters reaches a digital mixer's 105 dB, and none of the analog ones listed does.
- In SPL terms, with a PA set so +4 dBu gives 110 dB SPL: the bus floor (about 96 dB below nominal) lands near 14 dB SPL and 16 engaged ladders (about 79 dB below) near 31 dB SPL, both under any audience or room noise; many Eurorack sources are noisier than either.

Sources: [Mackie 1202VLZ4 at Full Compass](https://www.fullcompass.com/prod/241164-mackie-1202vlz4-12-channel-compact-mixer), [Xone:92 at Pro Acoustics](https://www.proacousticsusa.com/allen-heath-xone-92-6-channel-club-dj-mixer-with-fader.html), [Pioneer DJM-900NXS2 specifications](https://www.pioneerdj.com/en/product/mixer/archive/djm-900nxs2/black/specifications/). The filter's −89 dBu is from its datasheet; breadboard test 6 measures it.

Open: the SSI2162's own output noise at full attenuation (datasheet figure not looked up), the idle noise of the three master feeds (AUX returns, compressor mix), and the stages after the summer. The NE5532 figures were checked on 2026-12-18 against TI SLOS075K (December 2025): 5 nV/√Hz and 0.7 pA/√Hz typical at 1 kHz, as used; no maximum is given, so the results are typical values.
