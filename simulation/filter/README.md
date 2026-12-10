# Filter gain-structure simulation

Simulates one SSI2144 filter core to check the gain structure before the channel card schematic (`CLAUDE.md`: simulate before layout).

Run: `python3 simulation/filter/run.py` (needs ngspice on PATH; tested with ngspice 47). Output of the last run: `results.txt`.

## Model and its limits

Sound Semiconductor publishes no SPICE model for the SSI2144. `ladder.lib` is a behavioural 4-pole ladder: four gm-C stages whose transconductors saturate as tanh(v / 2Vt), with resonance as feedback k from output to input (k = 4 is self-oscillation, 12 dB of feedback, as in the datasheet). It reproduces the ladder's small-signal response exactly and its large-signal saturation approximately.

What it is good for: level against distortion, the passband loss caused by resonance, and resonance compensation.

What it is not good for:
- The SSI2144 uses Rossum's "improved ladder" (SSM2044 topology), which may be more or less linear than the plain ladder model. Treat THD figures as estimates within a few dB of level.
- Noise is not modelled. The noise figures below come from the datasheet (92 dB A-weighted dynamic range, noise floor to 1% THD).
- The chip's output current scale is not modelled; the make-up gain after the filter is set on the breadboard.

Levels: "internal dBu" is the level in the channel before the filter attenuator. Two gain structures are compared:
- **hot** (confirmed, `docs/decisions/channel-card.md` item 12): +4 dBu maps to ±20 mV at the chip, the datasheet nominal.
- **clean** (rejected alternative): +20 dBu maps to ±50 mV, the datasheet clip point. This puts +4 dBu at ±7.9 mV, 8 dB lower.

## Results

### Passband loss with resonance (fc = 1 kHz, small signal)

| k (Q current about k x 100 µA) | gain at 20 Hz | resonant peak | peak freq | with half compensation: 20 Hz / peak |
|---|---|---|---|---|
| 0 | 0.0 dB | – | – | 0.0 / – |
| 1 | -6.0 dB | -3.7 dB | 617 Hz | -3.0 / -0.7 dB |
| 2 | -9.5 dB | -1.8 dB | 818 Hz | -4.8 / +3.0 dB |
| 3 (max, 300 µA on a typical chip) | -12.0 dB | +3.5 dB | 928 Hz | -6.0 / +9.5 dB |
| 3.43 (300 µA on a chip that oscillates at 350 µA) | -12.9 dB | +8.1 dB | 961 Hz | -6.5 / +14.6 dB |

- The bass loss is exactly 1/(1+k): -12 dB at maximum resonance.
- Full compensation (make-up gain 1+k) restores the bass but lifts the resonant peak to about +15.5 dB above nominal, which would clip the stage after the filter (16 dB of headroom above +4 dBu). **Half compensation** (make-up gain √(1+k), half the dB loss) keeps the peak at about +9.5 dB on a typical chip and is the practical choice.
- At the 300 µA limit, the chip spread (oscillation at 350 to 450 µA) moves k between about 2.7 and 3.4; the worst case still stays below oscillation.

### THD against level, filter open (fc = 20 kHz, k = 0, 100 Hz tone)

| internal dBu | -10 | -6 | 0 | +4 | +8 | +12 | +16 | +20 |
|---|---|---|---|---|---|---|---|---|
| hot | 0.003% | 0.008% | 0.03% | 0.08% | 0.21% | 0.60% | 2.1% | 10% |
| clean | <0.001% | 0.001% | 0.005% | 0.01% | 0.03% | 0.08% | 0.20% | 0.59% |

### THD against level, cutoff lowered (fc = 1 kHz, k = 0, 100 Hz tone)

| internal dBu | -10 | -6 | 0 | +4 | +8 | +12 | +16 | +20 |
|---|---|---|---|---|---|---|---|---|
| hot | 0.05% | 0.13% | 0.53% | 1.3% | 3.4% | 8.7% | 19% | 26% |
| clean | 0.008% | 0.02% | 0.08% | 0.21% | 0.53% | 1.3% | 3.4% | 8.6% |

A ladder stage distorts little while the signal is far below cutoff (each stage follows its input) and more as the signal approaches cutoff. So distortion depends on where the cutoff is, not only on level.

### THD at +4 dBu with resonance (hot, fc = 1 kHz, 100 Hz tone)

k = 0: 1.3%, k = 1: 0.23%, k = 2: 0.07%, k = 3: 0.03%. The resonance feedback linearises the passband (and lowers its level).

### Noise (from the datasheet, not simulated)

The datasheet's 92 dB dynamic range runs from the noise floor to 1% THD. In the model, 1% THD with the cutoff lowered sits at about +3 dBu (hot) or +11 dBu (clean). That puts the noise floor at about -89 dBu (hot) or -81 dBu (clean), so the SNR at +4 dBu with the filter engaged is about **93 dB (hot)** or **85 dB (clean)**, A-weighted. Both meet the 85 to 90 dB target for the engaged filter.

### L/R tracking trim (from the datasheet, calculated)

Untrimmed frequency-control offset up to ±10 mV at -19 mV/octave is up to ±0.53 octave between chips. The per-chip trim must inject at least ±12 mV at the frequency control pin (with margin).

## Conclusions

1. **Hot drive works but is more coloured than the spec assumed.** With the cutoff open, +4 dBu gives under 0.1% THD. With the cutoff lowered toward the signal, it gives about 1.3% at +4 dBu and saturates clearly from about +8 dBu, not +12 dBu as `SPEC.md` assumed. The datasheet's "nominal ±20 mV" lines up with its 1%-THD reference, which is consistent with this.
2. **The trade is about 8 dB of SNR for about 6x less distortion.** Hot: about 93 dB SNR, about 1.3% THD at nominal with the cutoff low. Clean: about 85 dB, about 0.2%.
3. **Use half resonance compensation**, scaled with the Q control: passband loss at maximum Q drops from -12 dB to -6 dB and the resonant peak stays within the stage's headroom.
4. **Bench verification is required** for the real chip's distortion, noise and output scale before the channel card layout. Test plan and result tables: `BREADBOARD.md`.

## High-pass study **[proposed]**

The user asked (2026-12-08) for the channel HPF after all: 12 dB/oct, sharing the cutoff, resonance and CV in/out with the ladder, picked by two latching buttons like the others: BYPASS as now, and a new HPF button (lit = high-pass; the user, 2026-12-08, after toggles were tried in the simulator artifact). The HPF is in the prototype scope since decision 217 (2026-12-09, replacing 8); the circuit below is still only the candidate, not a decision. `hpf.py` (run by `run.py`) and `svf.lib` model the candidate circuit; the fit trial is `hardware/channel-card/scripts/hpf_trial.py`.

### Circuit

The SSI2144 is a low-pass ladder only, so the HPF is a second filter per side: a state-variable filter whose integrators are SSI2162 cells (the VCA already on the card) with TL072 halves. The SSI2162 passes current like a resistor (datasheet Rev 1.2, p4), so cell plus op amp inverts and a voltage-controlled damping cell needs an inverted copy of the output; that inverter also gives the output the input's polarity. Per side: summer, integrator 1, integrator 2, inverter (four op-amp halves) and three cells (two integrators, one damping cell from the output into integrator 2, its control following the cutoff). Per card: three SSI2162, four TL072, one more DG413 (LPF / HPF select ahead of the bypass switch, both buttons carrying logic only, decision 152), four 15 nF C0G, 10 kΩ integrator resistors (the datasheet's recommended value), an output coupling pair per side.

- **Cutoff:** FCV through 3k6 into the four integrator control pins (5 kΩ each) with 620 Ω to AGND gives 198 mV per octave, the cell's law; 15 nF puts unity cell gain at 1.06 kHz, the ladder's mid position, so no offset is needed. CV IN and CV OUT work unchanged in both modes.
- **Resonance, like the ladder's (target A, the user 2026-12-10; values [proposed]):** the HPF starts to self-oscillate at about the pot position where the ladder does, settles at about the ladder's level, and with JP182 open (resonance limit) it never oscillates. Three additions per side and one control stage per card:
  - **Regeneration:** 33 kΩ from the inverted output into integrator 2's cell. It takes a fixed 0.30 off the damping (1/Q) at every cutoff; the damping cell (now 6k2) supplies 1.61 at the pot's low end (Q 0.76) and less as the pot turns, so the net damping crosses zero at a set wiper voltage.
  - **Limiter:** 10 kΩ / 5k6 divider from the band-pass output, and a 1N4148W pair (SX-D-003, already on the card) from its tap into integrator 1's cell. Above about 0.9 V peak it adds damping, which sets the oscillation level and holds a hot signal at the resonance off the rails. Driven from the band-pass output it leaves the passband alone: a tone well above the cutoff never reaches it.
  - **Damping control:** a mix of the wiper QW and the node QLIM behind JP182 (the jumper sits between the wiper and R123/R173, so QLIM equals QW when fitted and falls to the pot's low end when open): 76 mV per wiper volt with the jumper fitted, 27 mV with it open. One jumper then limits both filters. The mix needs high-value resistors, an offset from +15 V and one op-amp half as a buffer (the wiper cannot drive the control pins: `hpf.py` models the mix as ideal).

### Results (`results.txt`)

| Question | Result |
|---|---|
| Response | 12 dB/oct (−40 dB a decade below f0), passband 0.0 dB, non-inverting |
| Resonance, JP182 fitted | small-signal peak +8 dB at 10 % of the pot, +19 dB at 25 % (ladder +2 and +11 dB there), self-oscillation from about 40 % (385 µA of ladder bias; the reference ladder chip starts at 406 to 424 µA, pot 46 to 53 %) |
| Resonance, JP182 open | no oscillation; peak +10.3 dB at the pot's end (ladder +7.8 dB at its 280 µA) |
| Onset spread | pot 33 to 54 % for one error at a time (1 dB of gain in the damping path, 5 to 57 °C, rails 2 % apart), 26 to 87 % with all three together: it always oscillates before the pot's end. The op amps bring it 4 % earlier at 12 kHz |
| Oscillation | 0.77 V rms at 50 % of the pot to 0.97 V at the end (ladder on the bench: up to about 0.9 V), the same at 45 Hz and within +0.5 dB at 12 kHz; THD 0.4 to 1.9 %; frequency within 1 % of f0 |
| Level at the resonance | the peak is compressed as the level rises, like the ladder's (test 3): at 25 % of the pot +18 dB at −20 dBu, +6 dB at +4 dBu |
| Limiter's distortion, RESONANCE at 0, +4 dBu | 0.5 % at the cutoff, 0.09 % an octave above, 0.016 % a decade above (the hot-driven ladder: 1.3 % with the cutoff a decade above the tone) |
| Shared cutoff | HPF f0 within 0.03 octave of the ladder's nominal line across the pot (33 Hz to 35 kHz); up to 0.44 octave at the ends with the V/oct trim and the control pin tolerance at their limits (the trim is set for the ladder, the HPF has none) |
| Top of the range | the op amps raise the peak by 1 dB at the pot's top end and 2 dB at the FCV clamp; the oscillation stays limited there (1.3 V rms at the clamp) |
| Headroom | a sine at the resonant frequency stays off the rails up to +14 dBu at any RESONANCE setting (was +9 dBu at Q 4), up to +20 dBu with RESONANCE at 0; at +20 dBu with resonance the op amps reach their 13 V |
| Noise | −95 to −101 dBu A-weighted: SNR 99 to 105 dB at +4 dBu, quieter than the ladder (about 93 dB); close to oscillation the noise at f0 rises with the Q, as in any resonant filter |
| DC at the output | about ±5 mV above 300 Hz, rising to about 30 to 40 mV at the bottom of the range (typical offsets): the output needs its own coupling capacitors, or switching the mode clicks |

### Limits and open points

- The cell is ideal: no distortion (datasheet: 0.05 % typical at unity gain in class AB, 0.2 % at +20 dB) and an assumed noise change with gain. The resonance pot's taper is assumed.
- Above about 10.6 kHz the integrator cells run past +20 dB, the end of the SSI2162's specified gain range (+30 dB at the pot's top end). Either the HPF's control is clamped there (a high-pass above 10 kHz passes almost nothing anyway) or the capacitors get smaller, which raises the DC at the low end.
- **Looked up 2026-12-10 ("SSI2162 facts" below); the list as it stood:** the SSI2162's gain matching between cells and between chips, how its control law changes with temperature (taken as +0.33 % per K, which moves the onset from 40 % of the pot at 25 °C to 54 % at the 57 °C design air), what its input needs when three sources meet there (the input RC of SX-C-009), and its behaviour past +20 dB.
- **Onset against the ladder's:** both spread (the ladder 350 to 450 µA by the datasheet), so on a given card the two modes can start to oscillate up to about a quarter of the pot's travel apart. The damping cell and integrator 2's cell of a side should share one SSI2162 (matched cells); a trimmer on the control mix would line the two up exactly, at a trimmer's cost per card: not proposed.
- **The HPF's resonance comes on faster than the ladder's** below the onset (+19 against +11 dB at a quarter of the pot, small signal): a two-pole filter with one fixed regeneration resistor cannot follow the ladder's curve and also cross zero at the same place. A larger regeneration resistor ratio flattens it but doubles the onset spread.
- The control mix is ideal in the model. On the card the resistor from QLIM feeds a few microamps into R123/R173 when JP182 is open (at 1.5 MΩ about 4.5 µA per side, k about 0.05 with RESONANCE at 0): choose it as large as the op amp allows. The mix's node must sit inside the TL072's input range (the wiper itself goes down to −13.8 V).
- The limiter diodes are modelled as a 1N4148 at 25 °C; their drop falls about 2 mV per K, so the oscillation level falls about 10 % at 57 °C.
- Both filters keep oscillating when the other is selected or BYPASS is pressed; the select switch's off isolation decides what leaks through (layout and bench).
- One knob, two senses: fully clockwise the LPF is open and the HPF is closed. Pressing HPF with the knob at an end goes from full signal to almost none.

### SSI2162 facts (looked up 2026-12-10, `part-facts`)

From the datasheet Rev 1.2 (February 2023, soundsemiconductor.com/downloads/ssi2162datasheet.pdf; figures at ±15 V, Class AB, 25 °C) and AN701 Rev 1.1 (voltage-controlled filters with the SSI2164, which the datasheet's p5 points to, with the resistor and RC values adjusted). Typical values only: the datasheet gives no maxima for these.

- **Matching:** the two cells of a chip match within 0.07 dB at 0 dB (0.24 dB at −40 dB); gain accuracy ±0.30 dB at 0 dB and ±0.55 dB at ±20 dB (p2). Chip to chip is not stated beyond that. The study's 1 dB error in the damping path is on the safe side of the typical figures; the damping cell and integrator 2's cell belong in one chip.
- **Control law:** −33 mV/dB after 60 s of operation, unity at 0 V, each cell with its own pin (3 and 8); proportional to absolute temperature, about +0.33 % per K (p2, p4): the study's assumption holds. AN701 (p2, for the SSI2164) gives 180 mV per octave cold, 198 warmed up. Control pin 5 kΩ ±10 % with an internal 10:1 divider (p2, p4).
- **Input:** 10 kΩ with 110 Ω + 2.2 nF to ground (text p3; Figure 1 shows 2500 pF, Figure 6 2400 pF; "quite tolerant"); input resistance 3.75 k to 100 kΩ; about 1.9 mA peak input current, design for 1.8 mA (p2, p3). With several sources at one input the network is chosen for their parallel value (AN701 p9): 10 k with 33 k is 7.7 kΩ, in range.
- **Gain range:** +20 to −100 dB (p2). Nothing is specified above +20 dB. AN701 sizes its filters so the cells only attenuate (about 50 kHz at 0 V control; "positive-only" control voltages "to maintain stability and prevent excessive power consumption", p2), and warns of die heating that shifts the frequency when the output current is ten times a 1 mA input (p9).
- **Output:** a current into a virtual earth, compliance ±100 mV, offset current ±150 nA, control feedthrough −60 dB, no trim (p1, p2). THD 0.05 % at 0 dB, 0.20 % at +20 dB; noise at +20 dB not stated.
- **Supply:** ±6 mA typical, ±8 mA maximum, read as per chip (p2).
- **Filters:** AN701 (p2-3) marks a high-pass whose input goes straight into an integrator as not working (DC error builds on the capacitor); its state-variable filter (Figure 13, p7-9) closes the loop at DC like this study's. It asks for C0G capacitors and FET-input op amps (TL07x named), and for the cell's offset current to be counted at the low end.

Second pass (2026-12-10, read from the two documents directly):

- **Unused cell:** input and output to ground, control pin open or grounded (datasheet p4).
- **AN701's state-variable filter (Figure 13, p8):** 15 kΩ resistors throughout, 220 pF integrator capacitors and 360 Ω + 680 pF input networks (SSI2164 values), so the cells sit at unity gain at 48 kHz with 0 V of control and only ever attenuate; its resonance is a pot from the band-pass, and the note says this filter cannot self-oscillate ("lack of sufficient phase shift in the resonance feedback loop", p8). The study's regeneration resistor is what goes beyond the note: the bench has to show it.
- **Why attenuation only (p12):** at −660 mV a 1 mA input becomes 10 mA at the output; the note counts 150 mW more per cell on ±15 V and a die temperature rise that shifts the cutoff audibly and that outside compensation cannot follow. Gain above unity is allowed if the input resistors are raised in proportion (at a cost in noise).
- **Low end (p12-13):** the cell's output offset current is cancelled by the loop except at very low cutoffs, where the loop gain is gone; the note's remedies are a limit on the control range or a high-value resistor across each timing capacitor (which then sets the lowest cutoff). A DC offset of a few hundred microvolts to a couple of millivolts is normal otherwise.
- **Top end (p13):** the op amps and cells add phase, so the Q rises with frequency; a few picofarads across the integrators' input resistors compensate, the value found by trial.
- Class A brings nothing in a filter (more noise, offset and feedthrough, p13): Class AB stays.

What this changes **[proposed]**: with 15 nF the integrator cells run above 0 dB over the whole upper half of the knob (+21 dB at 12 kHz), where the output current is 1.1 mA per volt of signal; smaller capacitors move the cells toward attenuation (3.3 nF: unity at 4.8 kHz, +8 dB at 12 kHz, 0.25 mA per volt) and raise the DC at the outputs at the low end in proportion (the offset current is divided by the cell gain: about 30 to 40 mV at 33 Hz with 15 nF, several times that with 3.3 nF). The bench build takes both values on sockets and decides, with 1 nF as a third (unity at 15.9 kHz: attenuation only over the ladder's real range, as AN701 dimensions it; the control then needs an offset on the card and the low end one of the note's remedies).

### Fit, current and cost

- **Resonance additions (2026-12-10, not in the trial or the figures below) [estimate]:** per side three resistors and two 1N4148W, per card one op-amp half with about five resistors for the control mix: about 16 small parts and, unless the card has a spare half, a fifth TL072 (about +3 mA per rail); well under €1 per card at public prices.
- **Board:** `hpf_trial.py` adds the 73 parts to the placer. All 496 parts are placed (top 63 % covered, was 61 %), but not near the filter: one SSI2162 lands 60 mm away, the select switch 47 mm, the coupling cans 80 mm, and the total net length grows by 32 %. With the new chips underneath three parts find no place. So the area exists but the rear half of the card needs a new floorplan before this can be called a fit.
- **Panel:** the HPF button is one more GPBS850L with its LED. RESONANCE, HPF and BYPASS do not fit side by side in the 33 mm row (the button row uses an 11.5 mm pitch), so the trial puts HPF in front of BYPASS at the right of RESONANCE, clear of the audio header underneath; the rear one comes within a few millimetres of the CUTOFF knob. The row positions are a panel decision (205) for `/system`.
- **Current [estimate]:** three SSI2162 (6 mA typical, 8 maximum each) and four TL072: about +29 mA typical and +44 mA worst case per rail per card (now 111 / 94 typical). Eight cards on one power ribbon section would then draw about 1.1 A per conductor at worst case, above the 1 A socket rating (now 0.92 A): a `/system` budget question. (Settled 2026-12-10: as drawn the HPF adds about 33 / 52 mA per rail, and the power ribbon became 10-way with three conductors per rail, decision 224: 0.75 A at worst case for eight cards; figures in `docs/ARCHITECTURE.md`.)
- **Cost [estimate, public prices]:** about €18 to €19 per card (three SSI2162 are about €12 of it), about €75 on the 4-channel prototype; three more hand-soldered SSOP-10 per card.
