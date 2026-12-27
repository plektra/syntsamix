# Master card: checklists and reference

Read for layout, assembly, cost and value work; the session state is in `STATUS.md` (decision 151).

## Check before layout

- **Power header:** J901 is the 2×5 since decision 224 (10-way power ribbon; Würth 61201021621, SX-CONN-031; drawn 2026-12-12), wherever this list says 2×4; print "±20 V, NOT EURORACK" beside it.
- **ESD parts (decisions 210, 212, 226):** TVS D907-D915 at J903's pins, ahead of the receiver legs and the SC EXT buffer, short returns into the AGND plane; send tip clamps D601-D604/D621-D624 between R607/R609/R627/R629 and J603, J751 clamps D756-D759 at J751; the 10k series resistors R253, R353, R458, R531-R534, R632, R775 at the DG413 control pins they feed (the track before them carries the button, jack or PFL_ACT line); C914 near the panel controls and C915 near J101/J901, each straight between the AGND and PGND pours; jack sleeve pins (J751 pin 3, the J603/J903 grounds) straight into AGND; frame jumpers JP201, JP301, JP401-JP403, JP501-JP504, JP601, JP621, JP701, JP751 beside their pots, bridged; soldermask over all copper under panel openings.
- **Chain headers (decisions 109, 175, 203; `docs/MECHANICAL.md`):** J101 (audio, 2×17) on the underside at the channel card's audio header position: the same u from the master card's left edge and the same d as the channel card's J501 (trial u 28.0, d 180 **[proposed]**), long axis front to back, pin 1 toward the front, key on the same side as the cards. Its socket then sits 37.6 mm right of the last channel's (decision 242; the cable's standard spacing is now 42 mm), in place of the first section's right end socket; check it against the left-column pots and the power ribbons. Keep the underside band around J101 free as on the cards (header length plus 15 mm front and back, decision 175). J901 (power, 2×4) keeps its own two-socket ribbon from the power board: its position is free, placed with the master section.
- **Rear ribbons (decision 163):** J903 pin 25 (lift return) on its own trace straight to the star point NT901, not through the AGND pour; CHASSIS (pin 26) next to J902, R905 and C913. J603/J903 key slots and pin 1 to match the row boards (conductor n = pin n at both ends); measure the cable length at the first fit (no mock-up, decision 175).
- **Panel stack (decision 107):** top-side parts ≤ 9.0 mm. U901-U903 (TO-220) go on the underside (`docs/MECHANICAL.md`, Master section): U901/U902 on HS901/HS902 Wakefield 637-10ABPE, 25.4 mm below the PCB plus 3 mm to the cover (decision 174; the enclosure depth is a `/system` item, `MECHANICAL.md` still allows 25 mm); U903 L7805 without a heatsink. Heatsink footprint (two pins at 25.4 mm pitch) from the Wakefield drawing. Live tabs (+15 V, raw −20 V): heatsinks ≥ 3 mm from each other, the frame and the cover, or on insulating pads (decision 95). Zone (decisions 176, 188): at least about 190 mm behind the front rail's inner face and at least 10 mm inside the card's right edge (about 20 mm of air to the power board's parts; preferably near the middle). Power header: place it so the ribbon from the power board's J401 (about 164 mm behind the front rail, at the floor) crosses in front of the heatsink zone (less than about 185 mm); the chain 1 feed crosses there too; no chain cable under a heatsink. Check the floor height under the card where the ribbons cross (the floor drops toward the front: 20 mm inside at the front rail, 40 mm at about 190 mm). With decision 240's 84 mm rear the floor is deeper: recheck the zone and the 185 mm cable crossing at layout.
- **Footprints:** D705-D712 `D_SOD-123F` pads are 1.1 mm wide; widen to the maker's 1.5 mm (R+O 1N4007W datasheet Rev 2.0). Würth IDC drill 1.1 mm. R421 next to U402 (a tempco part may return on its pads).
- **Fire safety (decision 235):** meter bezels in UL 94 V-0 filament; panels on UL 94 V-0 FR4; rear-piece slots at least 15 mm in plan from any part on the raw ±20 V.
- **Headphone jack (decision 169):** J751 (KK 1x3) near the NYS230 cutout, at least about 90 mm behind the front edge; pin 1 tip, 2 ring, 3 sleeve. The cutout clears the NYS230 body (depth measured on the sample). Bezel windows for the 0805 meter, GR and PFL LEDs (decision 170) placed with the panel artwork.
- **Back-to-back pairs (decision 172):** place each pair's two CP_Elec_5x5.4 side by side with a short − to − link; DRV135 sense pairs C707/C728 … C710/C731 next to U703/U704.
- **Beat LED (decision 221):** keep U753B's output track (BT_CMP, a ±13 V square wave) and R769 away from the high-impedance nodes BT_B and BT_BP (R767, C761, C762, R768 close together at U753 pin 6) and away from audio; C763 at Q751; D755 under its bezel window beside the PFL LED D752, LED current returning to PGND.
- **Hand-soldered ICs (decision 150):** keep them reachable with an iron (no parts tight against the SOIC/SSOP pins), and mark them in the JLCPCB BOM/CPL export as not placed.
- **Breadboard:** the ducking through the channel's 10 ms smoothing (decision 97); the bottom of the master level pot (about −102 dB, decision 103); the compressor makeup at +22 dB (decision 89; two SSI2162 and two TL072 from the third Electrokit order and the SSOP-10 1.00 mm adapters from Tindie, all in hand since 2026-12-12: `simulation/BENCH.md`); the back-to-back 10 µF pairs (decision 172) ride on the channel's breadboard test 11 (pair against a bipolar at low frequency); the beat LED (decisions 216, 221; one TL072, two MMBT3904): the DG1022Z's two channels as reference and detuned voice (440 + 441 Hz at 1.23 Vrms each: one flash per second; then 40 + 40.5 Hz, and one channel alone, which must not blink), then real synth sounds through two PFLs; a poor result goes back to /system.
- **RoHS strict (decision 116):** every part needs a `RoHS: <source>` in `docs/parts.csv` before ordering (this session's parts all have one); lead-free finish and assembly.
- **Jack sizes (decision 118), panel fixing (decision 120), underside (decision 121):** as the master section decides.
- **Panel marking (decision 206):** MASTER TOP and MASTER REAR panels: underside legend only, in the 20 mm under the rear rail, clear of the screws and locating keys: revision block `MASTER TOP` / `r1 2026-12` (rear piece `MASTER REAR`) and `JLCJLCJLCJLC` for JLCPCB's order number; text at least 1.0 mm, 0.15 mm stroke; same revision in the panel board's title block.
- **Order codes:** RV501 Thonk dual code by analogy (confirm with the order); Tayda A-5370 (RV402) by hand.

## Cost-cut levers still open [proposed]

1. Done: AUX return MUTE and DUCK on the buttons (decision 177), DG413 ×10 → ×8. The other eight switch audio or are driven by logic or comparators; no relay has a spare contact on a switched signal.
2. Done: master meter, GR and PFL LEDs 0805 (decisions 162, 170, drawn 2026-10-13).
3. Done: the 16 bipolar 10 µF are back-to-back ROQANG pairs (decision 172), nothing consigned; the X5R ceramic option was dropped as on the channel (dearer than the pair, microphonics).
4. Not recommended: TPA6120A2 → NE5532 with a discrete buffer (weaker headphone drive); LM339 → LM393 (twice the packages).

## Component values (decision 134)

Values outside E24 after decisions 144, 146, 147 and 153, each with its reason:

| Sheet | Value | References | Reason |
|---|---|---|---|
| Headphones | 39R2 (2512) | R754, R758 | TI's TPA6120A2 output resistor for full level into 32 Ω (decision 94); no fee-free 2512 or 1206 value from 10 to 51 Ω handles about 0.65 W |

Remaining extended SMD types on the master that have no fee-free part: DG413 (hand-soldered here, JLCPCB on the channel), TPA6120A2, OPA2171, LM339, TL062, 10k 0.1 % (SX-R-107, receiver match), 220p C0G, 10 µF / 47 µF 35 V electrolytics, 39R2 2512; `python3 tools/costs.py extended` lists them.

Fee-free part swaps already drawn (decision 137, 2026-10-10): button LEDs on the per-colour basic parts (MUTE red; DUCK, COMP BUS, COMP ON, SC BUS green; SC LPF white (lit = filter in, 199); SC LISTEN yellow); D504 BAT54W; D705-D712 1N4007W SOD-123FL; U641 DG411 → DG413 with a Q601 inverter (R612, R613) making MONO1 for send 1, Q601's emitter on PGND (invariant 4; the user chose PGND over the architect's AGND). R232/R332 30k1 → 30k (decision 153; SX-R-087 no longer used).

## Checks on delivery

- **Rean NYS216 sample:** height above the board (at most about 17 mm for the flat row boards, decision 162), height to the bushing centre, bushing length past the housing; pin roles with a meter against the footprint (decision 132).
- **Rean NYS230 sample:** depth behind a 1.6 mm panel (about 30 mm assumed, decision 162) and pin roles (decision 169).
- **Molex 217797-1031 lead:** pin order of the free ends (decision 169).
- **Meter transient response (decision 93; noted 2026-12-19, not measured):** the same detector as the channel meter (1 kΩ into 1 µF, 680 kΩ fall), so the same figures and test as in `hardware/channel-card/CHECKLISTS.md`, "Check on first delivery or assembly": bursts shorter than about 3 ms read 1.5 to 8 dB low in an ideal model. On the first assembled card: feed a steady 1 kHz tone through a channel or an AUX return and set the master level so CLIP just lights (5.48 Vrms, +17 dBu, on the master bus), then N-cycle bursts of 1, 2, 5, 10 and 20 cycles, noting the top segment lit per side; repeat 1 dB higher. Any change of the attack resistors **[proposed]** is made on both boards alike, so the channel and master meters agree.
