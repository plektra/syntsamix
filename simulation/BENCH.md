# Bench test setup

Test equipment, cables and soldering supplies for testing the breadboard and the prototype cards, and the order that buys what is missing. Breadboard-specific notes stay in `filter/BREADBOARD.md`.

## Equipment

- **Signal generator: Rigol DG1022Z** (ordered 2026-12-01). 2 channels, 25 MHz, 50 Ω output, 20 Vpp into high-Z (±10 V: a ×1.5 op-amp stage is needed for the full ±12 V Eurorack input test). In the box: power cord, USB cable, one BNC-BNC cable, quick guide. **Set the output load to High-Z on both channels**: audio inputs are high-impedance, so with the default 50 Ω setting the real amplitude is twice what the display shows. Sine THD < 0.075 %: fine as a stimulus, not for measuring the mixer's distortion. DC output (a CV source, up to ±10 V): Arb, Select Wform, DC, then Offset sets the voltage (checked by the user 2026-12-10); confirm with the meter at the board.
- **Oscilloscope: Hantek DSO1060** with its two probes, in hand: no probes to buy (its meter's limits: `filter/BREADBOARD.md`, section 2). For millivolt nodes (the filter's ±19 mV input) use the probe's 1× setting if it has one.
- **THD, noise and frequency response:** a good audio interface with REW (Room EQ Wizard). The interface must measure cleaner than the mixer.

## Leads and clips (third Electrokit order, `filter/electrokit-order-3.csv`, added 2026-12-04, delivered 2026-12-12)

| Qty | Electrokit | Part | Use |
|---|---|---|---|
| 2 | 41002971 | Test cable BNC - IC-hook, 1 m (signal and ground hooks) | One per generator channel: clip onto any node or the input jack lugs |
| 2 + 2 | 41023091, 41023090 | Hirschmann KLEPS 2 hook clip, red and black, solder connection, hook up to 2 mm | Multimeter: hands-free on component legs, header pins and test points |
| 1 + 1 | 41012828, 41012831 | 4 mm stackable banana plug, red and black, screw terminal | Meter end of the KLEPS 2 leads (short wire: banana plug to the hook's solder cup) |

Ordered 2026-12-04 from elsewhere, arrived 2026-12-12: an SSOP-10 (1.00 mm pitch) to DIP adapter for the SSI2162 makeup check (master, decision 89): Kubis Electronics on Tindie, SOP10/SSOP10 1.00 mm, 3 per pack (https://www.tindie.com/products/qbiselectronics/sop10-soic10-100mm004-to-dip-04-3-pcs/). The SSI2162 and TL072 for it are on the third Electrokit order.

Not bought, on purpose:
- Scope probes: the DSO1060's two probes are in hand.
- Balanced test cable, BNC/TRS adapter box, BNC tee, BNC-banana and BNC-RCA adapters: the input module is passive, so the two hook leads drive its jack lugs directly, and the probes read the outputs.
- Hirschmann KLEPS 3 ST / MICRO-KLEPS grippers and BNC-AL 0.64 leads: dupont-type contacts, not wanted. KLEPS 30 (41017411) is too coarse.
- SMD grabbers (Pomona 72906, about 20 USD each at Mouser): KLEPS 2 is not small enough for SOIC/SSOP pins; buy these if the SMD boards need hands-free readings.
- Flux: Kester 951 no-clean flux pen, 10 ml, ordered 2026-12-04 from NileTech, arrived 2026-12-12 (niletech.fi, IS18-185, 6.90 €; the user identified it as Kester 951, the shop page names no maker and says "rosin flux"). Kester 951 is low-solids, halide-free, no-clean, J-STD-004 ORL0, for leaded and lead-free solder. Still clean it off the filter and other high-impedance nodes with isopropyl alcohol, and run the EKB14 health checks (`filter/BREADBOARD.md`, section 2) after soldering a chip. Why local: Electrokit does not ship its TK83 pen, its isopropyl alcohol or the spray nozzle to Finland (2026-12-04), and Partco listed no flux (2026-12-04). Electrokit's flux gel (41017828) is ROM0 (moderate activity): not for the high-impedance nodes. SMD291 (REL0) from Mouser or RS if the pen is not enough.
- Flux remover: optional, no-clean residue comes off with isopropyl alcohol. If wanted, from an EU shop (aerosols often cannot ship from Mouser), e.g. Chemtronics Flux-Off No Clean Plus, MG Chemicals 4140A, Electrolube FLU.

## Drive and measurement

- **Balanced source:** CH1 hook on the input jack's tip (hot), CH2 hook on its ring (cold), both ground hooks on the sleeve. CH2 at 180° to CH1 gives full differential drive; CH2 in phase is the CMRR test.
- **Unbalanced source:** one hook lead on the tip, ring tied to the sleeve.
- **Second source:** CH2 on its own lead into another input or node (for example the sidechain).
- **Scope:** probe 1 on the input node, probe 2 on the output: true drive level, gain, phase and clipping at once. The scope reading is the real level; the generator's display is right only with High-Z set. For a balanced input, read hot and cold first, then move one probe to the output (the scope has two channels). Probe ground clips to circuit ground only. The scope cannot measure THD or noise: use the audio interface and REW.

## Test plan with the DG1022Z and the scope

1. **CMRR (balanced inputs):** the same in-phase signal to hot and cold; the channel output should be close to zero. Repeat with CH2 at 180° to verify the full differential gain.
2. **Ladder LPF frequency response (SSI2144):** sweep into a channel, scope on the output, synced to the sweep marker. Check the cutoff range, the 24 dB/oct slope, the resonance peak and self-oscillation.
3. **Sidechain compressor:** CH1 a steady tone into a channel; CH2 a low-frequency burst (kick-like) into the sidechain input. Observe gain reduction, attack and release on the scope. Sweep CH2's frequency to test the sidechain LPF: high frequencies should cause less gain reduction.
4. **Headroom and clipping:** raise the input level until the output clips; note the clip point per stage relative to +4 dBu nominal.
5. **AUX sends:** verify level and routing on both AUX outputs per channel.

## Soldering and cleaning

- Solder: Chip Quik SMDSW.020 Sn63/Pb37 rosin-core wire (in hand) for test boards only. The mixer's own boards are hand-soldered lead-free (RoHS): Sn99 Ag0.3 Cu0.7 0.56 mm no-clean wire (Electrokit 41022841, third order), iron about 350 °C, with the flux pen; keep the two wires apart. Extra flux: the locally bought no-clean pen or SMD291. Never the Stannol Kontakt solder paste (residue leakage on the SSI2144 adapters: `filter/BREADBOARD.md`, section 2).
- Clean "no-clean" flux anyway on high-impedance and low-noise analog nodes (input stages, filter): residue can cause leakage and noise.
- Desoldering braid: Chemtronics desoldering wick 1.9 mm × 1.5 m (Electrokit 41000513, third order). The page does not state its flux type: wet it with the flux pen before use (the braid in hand did not draw without flux).
- Isopropyl alcohol: bottled, not a spray can, bought locally (for example Motonet IPA Isopropanoli 1 l, 99.94 %, product 60-01015); an empty pump-spray bottle if spraying is wanted. For flux residue, pour a little into a small glass and dip the brush, so it goes only where it is wanted.
- Procedure: remover and a stiff ESD-safe brush, wick away the residue, rinse with isopropyl alcohol, let it dry fully before power-up.
- Keep remover away from pots, faders and relays: it washes out their lubricant.
