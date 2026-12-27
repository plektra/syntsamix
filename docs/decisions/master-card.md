# Master card decisions

The master/compressor card (`hardware/master`): AUX returns and sends, compressor and sidechain, master out, master meter, headphones, output protection and the card's power sheet. This file holds the scope and part choices; the sheet-by-sheet implementations are in `master-card-sheets.md`.

Current rulings (decision 154): each entry says what holds now, with later refinements folded in. The full text (figures, sources, rationale, rejected options) is in `record/master-card.md` under the same number; read it when a figure or source is needed or before reopening a decision. Numbers are global and never reused. Text marked **[proposed]** still needs the user's confirmation.

## Decisions

5. Compressor with a selectable, routable sidechain input
6. The sidechain filter is an LPF (main intent: bass pumping)
15. Headphone output on the master (master bus, or cue while PFL is active: 28, 94)
24. Mono AUX: L/MONO jacks; a send gives (L+R)/2 on L when R is unplugged; returns normal L to R. Returns have level and a main/compressor bus switch
29. Stereo LED meter always showing the master bus (no switching to cue, 43)
44. Performance compressor controls: Amount (threshold and makeup together), Release, Mix (dry/wet parallel), click-free on/off button, five gain-reduction LEDs, sidechain LPF frequency and in/out (199), source select. Attack (fast), ratio (about 4:1) and makeup range preset inside
45. Sidechain source INT (compressor bus) / BUS (sidechain bus) / EXT (jack): SC BUS button, overridden by a plug in EXT (90). Per-channel SC send taps pre-fader and pre-mute (ghost triggering from muted channels). EXT DC-coupled for audio and Eurorack envelopes/gates up to ±12 V. SC LISTEN sends the filtered sidechain to the cue bus
49. Master meter: stereo, 12 segments per side (−30, −20, −15, −10, −6, −3, 0, +3, +6, +9, +12, clip) after the master level; 0 = +4 dBu; clip about +17 dBu internal (+23 dBu at the balanced outputs). All meters are peak-reading with a fall of about 1-2 s
51. AUX sends: dual-gang master pot per send (−∞ to 0 dB), impedance-balanced TRS at +4 dBu. AUX returns: G = ½ receiver (TL072 since 148) with a −6 / +6 dB jumper (pro/Eurorack vs pedals), a linear level pot on an SSI2162 VCA (−∞ to +10 dB), mute and main/compressor bus switch
56. Headphones: dual-gang volume pot, high-current driver (TPA6120A2, 84), 32 to 600 Ω, 6.3 mm panel-mounted jack (Rean NYS230) on the master top panel, cabled to header J751 on the card (162, 169)
57. Compressor detector: feed-forward, peak-sensing, log conversion on a matched transistor array (AS3046D, 82). Amount 0-30 dB, Release about 50 ms to 1.5 s, attack about 1 ms, ratio 4:1, gain-reduction LEDs at 1/3/6/10/15 dB
58. Power-up/down protection: relays on main and headphone outputs, about 2 s turn-on delay, instant drop-out when the chain voltage falls (both raw rails, 128); AUX sends unprotected
82. Log detector transistor array: Alfa AS3046D (SOIC-14), not at LCSC (hand-soldered, 150)
83. Main balanced outputs: one OutSmarts-type driver per side (DRV135UA since 125), +24 dBu balanced, no overload into a TS cable. Cost-cut candidate: two NE5532 halves per side. AUX sends stay impedance-balanced
84. Headphone driver: TI TPA6120A2 (HSOP-20 PowerPAD, ±15 V; LCSC C70439); the thermal pad needs copper and vias
85. Output relays: three Omron G6K-2F-Y DC12 DPDT (LCSC C397194): main L (hot, cold), main R (hot, cold), headphones (L, R); circuit in 92
125. Main output driver: TI DRV135UA (LCSC C544663), pin for pin with the end-of-life THAT1646S08 (symbol `syntsamix:THAT1646` kept); 10 µF non-polarised capacitor at each sense pin; a TS plug puts it in TI's single-ended mode at +6 dB
150. Master DG413 ×8 (177), SSI2162 ×4, DRV135UA ×2 and AS3046D ×1 are hand-soldered by the user on the prototype's populated master (Assembly = "hand (decision 150)", counted by `tools/costs.py`). A production build machine-places them (190; one bad joint on the only master silences the mixer)
169. Headphone jack (162): panel-mounted Rean NYS230 (SX-CONN-019, open-frame 3-pole, no switch contacts used) on the master top panel; on the card J751 is a Molex KK 254 1x3 header 22-27-2031 (SX-CONN-020: 1 tip, 2 ring, 3 sleeve/AGND); the cable is the ready-made Molex 217797-1031 (SX-CONN-021, 150 mm, free ends soldered to the jack), nothing crimped by hand
170. Master LEDs all 0805 JLCPCB basic parts under printed bezels (162): meter as the channel (KT-0805G, KT-0805Y, NCD0805R1), the five gain-reduction LEDs yellow KT-0805Y, the PFL-active LED D752 KT-0805Y; no 3 mm LED left on the master
196. Master level on a 60 mm fader instead of the rotary pot (the user, 2026-11-24; refines 92): same 10 kΩ linear law (144), level with the channel faders, the stereo meter beside it. Drawn 2026-11-24: RV701 is the channel's Bourns PTA6043-2015DPB103 (SX-POT-001)
243. Main outputs on XLR, booth output on TRS (the user, 2026-12-27; refines 118, 125, 162, 163, 242): the main L and R outputs leave on two male 3-pin XLR panel connectors (D-size, 24 mm hole) in place of their 6.3 mm TRS pair; the DRV135 drivers stay. The master gets a booth output on a 6.3 mm TRS pair. Master rear **[proposed]**: the XLR pair in the lower two rows at the left with the booth pair above it; at the right four columns 20 mm apart: SC IN, the ground-lift switch and nine exhaust slots (2.7 cm²) in the top row, the four AUX send jacks in the middle row, the four returns in the bottom row. The master stays 140 mm and 242's 120 mm proposal is dropped. Preliminary part Neutrik NC3MD-LX (flange 26 × 31 mm, cutout 23.6 mm, from the maker's drawing). Open: how the XLRs are wired, where their shell contact and flange connect, and how the row boards are divided; the booth output's source, level control, driver and supply current; pin 2 hot and the rear legends **[proposed]**

Rationale notes (performance compressor; send master pot vs return gain jumper): `record/master-card.md`.
