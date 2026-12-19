# System noise budget

Calculated, not simulated (2026-12-19): `run.py` writes the table in `results.txt`. Path, sources and what is not counted are in the script's docstring. All figures are typical, A-weighted, at the main output with the master fader at 0 dB, as SNR against +4 dBu.

| Condition | 4 ch | 8 ch | 16 ch |
|---|---|---|---|
| Every fader down | 95 to 98 dB | 93 to 96 dB | 91 to 95 dB |
| Every channel open at 0 dB, filters bypassed | 94 dB | 91 dB | 88 dB |
| Every channel open at 0 dB, ladders engaged | 86 dB | 83 dB | 80 dB |

- One channel, filter bypassed: 101 dB SNR, 111 dB dynamic range to the soft-clip onset (`SPEC.md` section 5 asks for more than 100 dB). Ladder engaged: 92 dB SNR.
- The range with the faders down is the SSI2162's noise at full attenuation, which its datasheet does not state: none, or the same as at unity. A bench measurement settles it.
- The ladder's −89 dBu A is derived from the datasheet's 92 dB dynamic range and a simulated distortion point. Breadboard test 6 measures it; it decides the last row almost alone. It holds for the default hot drive; the medium-drive jumper is about 4 dB worse (`docs/SPEC.md` section 5).
- The HPF is not in the table: calculated at −95 to −101 dBu A it is quieter than the ladder (`../filter/README.md`), so the ladder row is the worst case. Its values are **[proposed]** until breadboard test 15.
- **The compressor's makeup lifts the COMP bus noise when nothing plays.** Four ladder channels on COMP, fully wet: 76 dB SNR at +10 dB of makeup, 64 dB at the full +22 dB (4-channel unit; about the same at 16). Any compressor does this; AMOUNT or a bypassed filter lowers it. The VCA's noise above unity gain is assumed to rise with its gain.
- With a PA set so +4 dBu gives 110 dB SPL: 16 ladders open about 30 dB SPL, 16 faders down 15 to 19 dB SPL, full makeup with 4 ladders about 46 dB SPL.
