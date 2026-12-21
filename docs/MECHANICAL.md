# Mechanical interface

Status: **[confirmed]** where a decision is named; sections marked *open* are still to settle in a `/system mechanical` session. Decisions behind this file: `decisions/mechanical.md` items 55, 59, 75, 86, 106 to 109, 119 to 121, 160, 162, 176, 188, 201, 203, 205 to 208, 222, 225, 228 and 233; `decisions/power.md` items 168 (power LED), 182 (brick jack), 185 and 186 (power board size and form); `decisions/system.md` item 175 (multi-drop chain cables); `decisions/channel-card.md` item 197 (panel option C); `decisions/system-rules.md` item 118 (jack sizes).

The mechanical contract between the boards, the panels and the frame: what every board layout must fit. Changed only by a confirmed decision (invariant 5 in `ARCHITECTURE.md`).

## Format (decision 59)

Desktop unit. One PCB per channel strip under its own top panel strip; channel input jacks on the passive input module behind the rear panel (decision 62, position: decision 160); front and back aluminium rails cut to length with wedge side cheeks (oak, decision 234), so the top panels slope toward the player (decisions 160, 162); left to right: the channel strips, the master section, the power bay (decision 162); chain ribbons run under the strips between neighbours. Top and rear panels are black FR4 with white legends from the PCB maker.

## Strip envelope (decision 106)

| Item | Value |
|---|---|
| Strip pitch | 35.0 mm |
| Top panel strip width | 34.8 mm (0.2 mm gap to the neighbour) |
| Panel material | FR4, 1.6 mm |
| Channel card PCB width | at most 33.0 mm, centred on the strip |
| Control area (between the rails' inner faces) | at most 320 mm deep (decisions 106, 108) |
| Top panel length | control area + 2 × 20 mm on the rails, at most 360 mm (decision 108) |
| Channel card PCB depth | fits between the rails: at most 318 mm (1 mm clearance to each rail; decision 108) |

Sixteen strips are 560 mm wide before the master section. Unit width: 35 mm × (channels + 5) plus the cheeks (master 4 strips, power bay 1; decision 162): about 315 mm for the prototype, 735 mm for 16 channels.

## Channel strip panel layout (decisions 55, 106, 195, 197, 205, 222, 228, 233)

Rows from top (rear) to bottom (front), following the signal flow; within a row, left to right. Positions confirmed by decisions 205, 222 and 228; knobs by decision 208, panel art by decision 207; legend wording **[proposed]**:

1. TRIM (12 mm knob) | [LOW CUT] (decision 197)
2. Cutoff CV IN | CV OUT jacks (3.5 mm Thonkiconn, vertical, on the channel card; decisions 118, 165), IN left and OUT right, 16 mm between centres, centred on the strip (decision 166)
3. CV AMT (cutoff CV attenuator, 12 mm knob) | [+KNOB] (CV ONLY / CV + POT; decisions 197, 198)
4. CUTOFF (19 mm knob, dark red)
5. [HPF] in front of [FILTER BYPASS] in the left column | RESONANCE (12 mm knob) on the right, level with the middle of the two buttons (decision 222)
6. AUX 1 and AUX 2, staggered left and right (decision 195)
7. [SC SEND] [DUCK] [COMP BUS] in one row (caps at most about 10 mm on an 11 mm pitch; 8 mm caps, decision 195)
8. [PFL] behind [MUTE] in the left column | BALANCE (12 mm knob) on the right, above the fader (decisions 227, 228)
9. 8-LED meter beside the 60 mm fader, at the front edge: printed bezel flush in one panel slot, 6.0 mm pitch, the column centred on the fader's travel (decisions 119, 233)

Positions (decision 205): d = distance from the card's front edge, u = from its left edge seen from above; the card's front edge is 1 mm behind the front rail's inner face and 21 mm behind the panel's front end. Source of truth: `ROW` in `hardware/channel-card/scripts/floorplan.py` and `panel_render.py` (the rows of decisions 222 and 228 and the meter position of 233 enter both scripts with the channel card's re-placement; until then this table leads).

| Item | d (mm) | u (mm) |
|---|---|---|
| Fader (travel centre; body d 19 to 95) | 57 | 25.5 (9 mm right of the centreline) |
| Tape strip | 25 mm of blank panel in front of the fader | |
| Meter column (CLIP / −30; bezel d 32.5 to 81.5; decision 233, 87 / 45 before) | 78 / 36 | 4.0 |
| MUTE | 99 | 8.5 |
| BALANCE (pins in front of the shaft; legend at d 91.5, on MUTE's baseline, **[proposed]**) | 107 | 24.5 |
| PFL | 110.75 | 8.5 |
| SC SEND, DUCK, COMP BUS | 127 | 5.0, 16.5, 28.0 |
| AUX 2 | 151 | 23.0 |
| AUX 1 | 173 | 10.0 |
| BYPASS | 216.875 | 8.5 |
| RESONANCE (pot turned 180°, pins behind the shaft: the audio header's body ends at d 206 underneath) | 211 | 24.5 |
| HPF | 205.125 | 8.5 |
| CUTOFF | 236 | 16.5 |
| CV AMT, +KNOB | 261 | 8.5, 24.5 |
| CV IN, CV OUT | 281 | 8.5, 24.5 |
| TRIM, LOW CUT | 303 | 8.5, 24.5 |
| Section lines | 116.6 (decision 228; 115.6 before), 134.3, 188.6, 288.0 | full width |

Button LEDs sit 5.9 mm behind each plunger. Knobs (decision 208): Thonk T18 push-on, Davies 1900h clone (12 mm at the base, 16 mm tall) on every pot, Mini MXR (19 mm wide, 15.5 mm tall) on CUTOFF; colour by section: CUTOFF dark red, AUX dark blue, the rest black (master: compressor mustard, sidechain forest, AUX sends and returns dark blue). Fader cap **[proposed]**: Sifam Sleek (Thonk), grey on the channels, white on the master. Panel art (decision 207): white stage bars with knocked-out names and flow arrows on the section lines, a scale arc at every pot (RESONANCE 0, 5, 10), condensed legends, all in the legend print. Legend places (decision 233): every button legend hangs from its own cap, baseline 7.5 mm in front of the button's centre (3.5 mm in front of the cap edge), on the channels and the master alike; PFL and BYPASS, with another cap right in front, carry it in the gap between the two caps (6.8 mm); pot legends stay 11 mm in front of the shaft (CUTOFF 14.7, BALANCE 15.5). Legend wording as drawn by `panel_render.py` **[proposed]** (the user may adjust it).

## Panel stack (decision 107)

| Item | Value |
|---|---|
| PCB top to panel underside | 10.0 mm, set by the Alpha 9 mm pots (10 mm body) |
| Panel | 1.6 mm FR4; top surface 11.6 mm above the PCB |
| Pots (RD901F-40, RD902F-40) | hold the panel: M7×0.75 bushing 5 mm, washer 0.4 mm and nut 2 mm (4.0 mm of thread used); shaft 6 mm T18 knurled, L = 15 mm from the body face, about 13.4 mm above the panel, push-on knobs (decision 114; parts by decision 208); bushing thread from Alpha's RD902F drawing, confirmed by Thonk support for the Thonk T18 pots (2026-10-09); check the nut fit on the first delivery |
| Fader (PTA6043, DP lever 15 mm) | frame top 6.5 mm above the PCB; screwed to the panel with two M2 screws (holes 71 mm apart) through 3.5 mm spacers; lever about 10 mm above the panel; slot about 4.5 × 65 mm |
| Top-side height limit | at most 9.0 mm under the panel (1 mm clearance), except parts that pass through it |
| Buttons (GPBS850L) | printed caps take up the height (measure a sample) |
| Channel meter (decisions 119, 233) | 0805 LEDs on the PCB under a 3D-printed bezel (V-0 filament, decision 235) 11.6 mm tall, face flush with the panel top, through one slot about 5 × 49 mm; 8 windows at 6.0 mm pitch (about 4 × 4.5 mm, 1.5 mm walls); located by the slot and two printed pegs in 1.5 mm non-plated PCB holes; column at u 4.0, centred on the fader's travel: CLIP / −30 at d 78 / 36 (decision 233) |
| Cutoff CV jacks (IN, OUT) | 3.5 mm Thonkiconn PJ398SM (decisions 118, 166), each: body 9 mm on the PCB, 1 mm printed washer on the unthreaded bushing collar to the panel underside, M6×0.5 nut on top (2.9 mm of thread left) |

Assembly order: screw the fader to the panel first, then solder it to the PCB, so its joints carry no stress. The fader is therefore hand-soldered, not assembled by the PCB maker.

## Card fixing (decisions 108, 120)

- Each top panel rests on the front and back 2020 rails, covering each rail's full 20 mm top face.
- One M3 button-head screw (ISO 7380) per end (two per panel), on the strip's centreline, into a drop-in M3 T-nut in the rail's top slot (slot centre 10 mm from the rail edge) (decision 120).
- A 3D-printed locating key under each panel end sits in the rail's top slot and stops the panel rotating in its plane (decision 120). Check rattle and twist on the prototype; the second screw per end (decision 108) returns if needed.
- The card hangs from its panel by the pots and the fader (decision 107); nothing on the PCB reaches over a rail.

## Chain headers (decisions 109, 175, 224)

- Left to right: the channel strips, the master section (4 strips), the power bay (1 strip) (decision 162).
- Every channel card: one audio header (2×17) and one power header (2×5, decision 224) on the underside, long axis front to back, **pin 1 toward the front**, key on the same side on every card (decision 175). Every card is the same, so the sockets sit at the 35 mm strip pitch.
- Header positions (decision 203): behind the fader zone, each header along one card edge where no control pins stand above its body, placed the same on every card; the audio and power headers need not share a line or a depth. The power header stays in front of the master's heatsink zone (less than about 185 mm behind the front rail's inner face, decision 188). Values (decision 205; u from the card's left edge, d from its front edge): power header J503 at the left edge, u 5.0, pin 1 at d 136.8 as before, body d 131.1 to 152.5 (centre d 141.8; one pin pair longer toward the rear than decision 205's 2×4 header, decision 224); audio header J501 at the right edge, u 28.0, centre d 180 (body d 154.0 to 206.0, pin 1 at d 159.7); header band d 116 to 221.
- Master audio header (decision 203): at the same u (from the master card's left edge) and d as the channel card's audio header, same orientation, so it falls one strip pitch right of the last channel's header and its socket sits at the standard 37 mm spacing; on the first section it takes the place of the right end socket, crimped like a card socket.
- Audio cable: multi-drop sections of 34-way flat cable. A standard section has 8 card sockets about 37 mm apart on the cable (35 mm pitch plus about 2 mm so it bows instead of pulling; marked on a crimping guide) and an end socket at each end. The first section's right end plugs into the master; a second section (cards 9-16) joins the first's left end through the coupler board; a free end socket stays unplugged. End-segment lengths: *set at the channel and master layouts*.
- Coupler board (only for more than 8 cards): a small passive PCB with two shrouded 2×17 headers as on the cards, same orientation, pin n to pin n; held in the cable run under the strips by a cable tie or a printed clip, never on the bottom cover.
- Power cable: one multi-drop section per group of 8 cards (decisions 80, 175), 10-way Würth WR-CAB flat cable (decisions 178, 224), a feed socket at the power board and 8 card sockets. Chain 1 feeds the group next to the master (the prototype's cards), chain 2 the far group (full-size module only, decision 185). Chain 1's feed runs under the master section; chain 2's (about 0.5 m) along the rear floor in front of the input modules on printed clips on the bottom rear rail (decision 240), then forward to the power header position (no cross band under the cards). The master card has its own two-socket power ribbon.
- Unused card sockets may stay free: the prototype has one audio and one chain 1 power section with 4 of the 8 card sockets in use. Any card can be unplugged without breaking the chain.
- Crimping (by hand, IDC press or smooth-jawed vise): every socket of a section on the same cable face, stripe along the front edge. At card sockets the cable passes straight through; end sockets may take the strain relief (check the Würth drawing).

## Rear panel and input module (decisions 160, 240)

| Item | Value |
|---|---|
| Rear panel | one black FR4 strip per channel, 34.8 mm wide (as the top panels), 1.6 mm, at 90° to the top panels, flat on the back faces of both rear rails (decision 240); the master section and the power bay have their own rear pieces (decision 162) |
| Rear strip fixing | one M3 screw into a T-nut in the back slot of each rear 2020 rail, the upper and the bottom one (decision 240) |
| Input module (6.3 mm) | PCB on edge in the front-to-back plane, between the two rear rails (41.7 mm clear; the jack pair needs 38.5 mm over its solder pads), square to the rear strip, centred on its strip; NYS216 jacks stacked, L/MONO above R, about 19 mm between centres; module about 40 mm tall; fixed only by the jack nuts on the rear strip; 2x6 box header facing forward (decision 181) |
| Why stacked | NYS216 is 17.7 mm wide across its pin rows (footprint from Rean's drawing): two side by side need 35.4 mm, more than the 35.0 mm pitch |
| Rear inside height | 84 mm at the rear panel: two 20 mm rails and 41.7 mm between them (decision 240); *confirm with the module layout and a measured NYS216* |
| Input cable (decisions 99, 180, 181) | self-made 12-way IDC flat cable, 150 mm, between the 2x6 box headers; channel card header J1 underneath, long axis along the card between the CV jacks, centre d 279.0, u 16.5 (drawn body d 267 to 291, pin 1 at d 272.7; decision 214, refining 205: pin field centred between the jack courtyards, body in front of the TRIM pot's pin); reach about 40-60 mm to the module's forward-facing header with a quarter twist **[estimate until the input module layout places J3]** |

## Frame shape (decisions 160, 240)

- Sloped: wedge side cheeks, flat bottom cover; the rear 84 mm inside between two 2020 rails, the front a single 2020 rail, 20 mm inside (decisions 162, 240), so the top panels tilt about 10.3° toward the player. Unit about 385 mm deep and 103 mm tall at the rear on its feet. Concept model: `hardware/mechanical/cheeks/`.
- Front: no member below the front rail; the bottom cover screws into the rail's bottom slot. Every underside part leaves 3 mm to the cover at its distance (decision 201): near the front only the fader and control pins and SMD parts up to 5.5 mm fit; a 10.5 mm hand-set part needs about 21 mm behind the card's front edge.
- The cards hang from their panels (decision 107): the tilt changes nothing on a board. The cheeks are the same for every channel count.
- Cheeks (decision 234): oak or a similar hardwood, CNC-routed by the user. They do not conduct: bonding wires link the three rails and the bottom cover (`CHAIN.md`, Grounding). Construction **[proposed]**: 18-20 mm thick, grain front to back; one 4 mm deep pocket per rail end, tilted to the panel slope; rails 8 mm longer than the inside width; one stainless M5 × 25 per rail end into the tapped bore (*check the bore of the profile bought*).
- Cheek relief and thickness (decision 235, fire): both cheeks are milled 5 mm deep between the rails, from the panel down to the cover, with a lip of about 3 mm along the top edge; no wood, lip included, within 5 mm of a part on 24 V or the raw rails (so no raw-rail part on a channel card's top side within 4 mm of its side edges); wood at least 6 mm thick everywhere. A bare 0.5 mm aluminium sheet, bonded to the frame, on the floor of the right relief.
- *At the frame drawing:* the cheek outline from the final rear inside height; how the flat cover meets the tilted front and bottom rear rails (their undersides rise about 3.6 mm toward the inside at the front rail's back and the bottom rail's back) **[proposed]**.

## Master section (decision 162)

| Item | Value |
|---|---|
| Width | 4 strips (140 mm), right of the channels; one top panel 139.8 mm wide, at most 360 mm long |
| Master card | at most 138 mm wide and 318 mm deep, hung 10 mm under its panel like a channel card (decision 107); audio header at the channel card's audio header position (same u from its left edge, same d, same orientation), one strip pitch right of the last channel's (decisions 109, 175, 203) |
| Controls | 13 pots, 10 buttons, stereo meter, 5 gain-reduction LEDs, headphone jack; three columns (compressor and sidechain, AUX, master/phones/meter) set at layout |
| Meters | 0805 LEDs under printed bezels as decision 119: 2 × 12 at 6.0 mm pitch, CLIP level with the fader's top travel end, so 9 mm further back than the channels' since decision 233 (deliberate), plus the 5 gain-reduction LEDs (yellow); the PFL-active LED is an 0805 under a bezel window too (decision 170) |
| Rear jacks | one rear piece 139.8 mm; 12 positions in 2 rows × 6 at about 23 mm: 11 jacks and the ground-lift switch, on two flat passive row boards fixed only by the jack nuts: output board (main L/R, AUX send 1 L/R, AUX send 2 L/R) and input board (AUX return 1 L/R, AUX return 2 L/R, SC EXT, ground lift), each cabled to the master card by one 26-pin ribbon (J603 outputs, J903 inputs and ground lift; decision 163). Needs the NYS216 at most about 17 mm tall above its board: *measure a sample*; if taller, on-edge 2-jack boards as the input module |
| Headphones | panel-mounted 6.3 mm stereo jack, nut on the master top panel, body through a cutout in the master card; Rean NYS230 cabled by a ready-made 150 mm Molex 217797-1031 lead to the KK 1x3 header J751 on the card (decision 169); at least about 90 mm behind the front edge (about 30 mm of depth, to measure on a sample) |
| Regulators | U901, U902 TO-220 on Wakefield 637-10ABPE heatsinks (12.67 °C/W, 25.4 mm below the PCB; LM317 TJ about 111 °C worst case at decision 167's 57 °C air, within the 125 °C rating, decision 174); U903 without a heatsink. On the card's underside, hand-soldered, at least about 190 mm behind the front rail's inner face, where the sloped floor leaves 40 mm below the panel underside (heatsink bottom 37 mm plus 3 mm to the cover; decision 176; figures from before decision 240, which clears them from about d 105-110, zone kept until the master layout; master-only exception to decision 121); ≥ 3 mm from each other, the frame and the cover (live tabs); heatsinks and tabs at least 10 mm inside the card's right edge, preferably near the card's middle, so about 20 mm of air separates them from the power board's parts (decision 188) |
| Power cables | the master's power ribbon and the chain 1 feed cross under the master section in front of the heatsink zone (less than about 185 mm behind the front rail's inner face); no chain cable passes under a heatsink; the master's power header is placed so its ribbon needs no other route (decision 188) |

## Power bay (decisions 162, 185, 186, 188)

| Item | Value |
|---|---|
| Width | 1 strip (35 mm) at the right end, with its own top strip (34.8 mm: power LED, logo, no controls) |
| Power LED | on the bay's top strip: 3 mm LED in a Bivar CR-104 clip, Ø4.47 mm (+0.10 / −0.05) hole in the 1.6 mm FR4 (flange 5.3 mm, ring 6.1 mm behind the panel), wired to J103 (decision 168); hole on the strip's centreline about 290 mm behind the front rail's inner face, clear of the rear bracket (decision 188) |
| Power board | small module (decision 185): on edge in the front-to-back plane, 177 × 35 mm, about 138 to 315 mm behind the front rail's inner face, top edge about 5 mm under the panel, bottom edge 3 mm above the cover, rising over the front 47 mm (decision 186); parts side toward the master, parts up to about 17 mm; ribbon headers along the bottom edge, pin 1 toward the front |
| Position across the bay | back face (bracket side) 6 mm from the bay's right edge at the cheek, so the parts end about 10 mm from the master section's edge; back-face copper at least 5 mm from the cheek; nothing touches the cheek (decision 188); the edge is the cheek's outer inside face: the 5 mm relief behind it holds the shield (decision 235) |
| Fixing | hangs from the bay's top strip on two brackets only, no fixing to the rear strip (decision 186); panels only, nothing on the cheeks; insulating hardware keeps PGND off the frame (invariant 8). Brackets printed in UL 94 V-0 PETG (decision 235), inverted L: vertical leg on the back face with a vertical slot, M3 from the parts side through H1/H2 into a heat-set insert; horizontal leg about 4 mm thick in the 5 mm gap above the board; one M3 button-head screw (ISO 7380) per bracket through the top strip on its centreline, about 309 mm (H1) and 144 mm (H2) behind the front rail's inner face, plus a printed anti-twist peg (decision 188); bracket drawing and the strip's holes *with the panel drawing* |
| Rear strip | brick jack Kycon KPJX-PM-4S (flange 25.2 × 14.2 mm, two M2.5 self-tapping screws 19.0 mm apart, about Ø13 hole, body 9.9 mm; decision 182) and power rocker (decision 157, cutout 19.2 × 12.9 mm for a 0.8-1.2 mm panel, 19.4 mm for 1.3-2.0 mm), upright side by side; exhaust slots where they leave room (decision 167); the board's rear edge ends about 25 mm in front of the strip: *check the rocker tabs with their receptacles on the frame* |
| Logo | SYNTSAMIX wordmark with speed trails (decision 207) on the bay's top strip, legend print, reading from the front, 120 mm long (letters 13 mm), from about 30 mm behind the strip's front end, clear of the rail screws, the power LED, the bracket screws and the anti-twist peg of decision 188 (its position to be fixed with the strip drawing) **[proposed]** (placement); smallest size 70 mm (footprints from `hardware/channel-card/scripts/logo_a.py`) |
| Module sizes | the prototype's small module for up to 8 channel cards (master and chain 1, decision 185); a full-size module with chain 2 after the prototype measurement; same bay and ribbons |

## Underside and bottom cover (decisions 121, 201)

| Item | Value |
|---|---|
| Underside parts | the chain headers (decision 175); hand-set parts (trimmers, jumper headers; decision 112), at most 10.5 mm below the PCB's bottom face; on a board whose assembly tier places both sides (today the channel card, decision 194) machine-placed SMD parts up to 5.5 mm tall anywhere, under the fader too, clear of through-hole pins (decision 201) |
| Gap to the cover | every underside part leaves at least 3 mm to the bottom cover at its distance d (decision 201); the gap below a card's bottom face is about 9.7 mm + 0.18 × d (d from the card's front edge: about 22 mm at d 70, 35 mm at d 140, 60 mm at d 279; decision 240) **[estimate until the frame drawing]** |
| Channel card items (decision 201) | input header J1 underneath, u 16.5 / d 279.0 (decision 214, see Rear panel and input module); regulators U501/U502 underneath under the fader, d about 62 to 79, facing the cover **[proposed until the layout rechecks copper and heat, decisions 110, 204]** |
| Header band | across the whole card width over each header's length plus 15 mm front and back (decision 175): only the headers and SMD parts up to 5.5 mm, at least 2 mm from each header's shroud; no hand-set parts (decision 201); the cable runs below at the sockets' depth |
| Bottom cover | metal, perforated as the air intake (decision 167) with round holes of at most 3 mm, preferably Ø2 at 3.5 mm pitch (decision 235); detachable, a few captive or quarter-turn screws: at the rear into the bottom rear rail (decision 240), at the front into the front rail's bottom slot (decision 162); off without touching side cheeks, cards or feet |
| Feet | on the side cheeks or the rails, not on the cover |
| Inside height | 20 mm at the front rail, 84 mm at the rear panel (decisions 162, 240); the channel card layout checks header, socket and cable depth against the inside height at the header distance (decision 175) |

## Ventilation (decisions 167, 223)

| Item | Value |
|---|---|
| Principle | passive, no fan on the prototype; design point: inside air 22 K above room temperature (57 °C on a 35 °C stage), up to 8 cards; parts and heatsinks checked at 57 °C air |
| Intake | perforated bottom cover, holes at most 3 mm (decision 235) |
| Exhaust, channel rear strip | four routed slots 2 × 30 mm in the jack zone, two in each band beside the jack nuts (from the left edge 2.5-4.5, 6.5-8.5, 26.3-28.3, 30.3-32.3 mm; 2.5 mm edge margin, 2 mm bars): about 2.4 cm²; legends and the top screw on the 20 mm in front of the rail; jack nut taken as about 15 mm across (*measure the sample*) |
| Exhaust, master and bay | master: slots where the jacks leave room (about 3 cm²); bay: round holes of at most 3 mm around the rocker and brick jack (about 1.2 cm² **[estimate]**); slots only at least 15 mm in plan from any part on 24 V or the raw rails (decision 235) |
| No openings | cheeks, top panels (spills) |
| Estimate | rise about 24 K (prototype), 27 K (8 cards), 30 K (16 cards) **[estimate]** with the channel HPF, BALANCE, wooden cheeks (decision 234), the bay's smaller vent (decision 235) and the 84 mm rear (decision 240), `tools/heat_budget.py` (rerun 2026-12-22); over the design point, which stays with the vents until the prototype is measured (decision 223) |
| Measurement | prototype: probe at the master heatsinks and over the middle channel card, one hour with every LED lit; full-size cooling decided after it |
| Check | the module PCB and jack bodies must not cover the four slots: the slot at 26.3-28.3 mm lines up with the module PCB's edge in the model; recheck at the input module layout |

## Panel marking (decision 206)

| Item | Value |
|---|---|
| Panels | every panel design: channel top strip and rear strip, master top panel and rear piece, power bay top strip and rear strip |
| Layer | underside legend (bottom silkscreen) only; nothing printed on the top faces |
| Place | the 20 mm covered by the rear rail (top panels: the underside on the rail's top face; rear strips: the inside face against its back face), at least 5 mm either side of the centreline (screw, T-nut, locating key, decision 120) |
| Revision block | one side of the centreline, two lines: `<PANEL>` / `r<n> <YYYY-MM>`; names CH TOP, CH REAR, MASTER TOP, MASTER REAR, POWER TOP, POWER REAR; r1 for the first order, rising whenever the panel design changes; the KiCad title block carries the same revision |
| Order number | the other side: `JLCJLCJLCJLC`, where JLCPCB prints its order number (order option "specify a location") |
| Text | at least 1.0 mm tall, 0.15 mm stroke (about the maker's legend minimum: *check its capabilities page before ordering*) |

## Panel hardware and ground (note)

Jack sleeves go to their own card's AGND, the sleeve pin straight into the AGND plane; FR4 panels do not conduct (`CHAIN.md`, Grounding). Pot frame legs and fader frames bond to the card's AGND plane through a 2-pad solder jumper, closed for the FR4 panels so a discharge into a pot nut, shaft or fader screw has a defined path, and opened for metal panels (a product-version option, decision 59), so those need no ground rework (decision 210; replaces the earlier rule to keep them off AGND). No exposed copper (soldermask only) under panel openings: the fader slot, button and LED holes. Touch points for the ESD test (decision 210): the rails and panel screws (frame), pot nuts and shafts, fader screws and levers, jack nuts, the NYS230 headphone jack's open frame (AGND); *check with a meter whether the PJ398SM's brass bushing is its sleeve*. A jack's metal bushing is usually its sleeve, so on metal panels jacks would need insulated bushings or insulating washers.

## Open

Settled in this order, each by a decision:

1. *Underside:* the left end segment and the inside-height check at the headers (values settled by decision 205, keep-out by 175), at the channel card layout; the input cable's reach at the input module layout; the chain 1 feed reaches the power header position after crossing under the master section in front of its heatsink zone (less than about 185 mm behind the front rail, decision 188), and the master layout checks the floor height where both power ribbons cross (rear, frame shape, master section and power bay settled by decisions 160 and 162; underside rules and cover by decision 121)
2. *Heat (full size):* the cooling for 16 cards after the prototype measurement (decision 167): a quiet fan in the power bay (expected) or less dissipation
3. *Bottom cover make:* material and thickness, joining, front fixing against the rail's tilt, finish and bonding (decision 235 sets only metal and holes at most 3 mm; proposal in `docs/CONTINUE-FROM-HERE.md`, Waiting)
4. *Wooden cheeks (decision 234):* the user's confirmation of the rail pockets and screws (fire rules, relief and shield settled by decision 235)
