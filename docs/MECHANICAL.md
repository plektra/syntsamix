# Mechanical interface

Status: **[confirmed]** where a decision is named; sections marked *open* are still to settle in a `/system mechanical` session. Decisions behind this file: `decisions/mechanical.md` items 59, 106, 109, 121, 160, 162, 176, 188, 201, 203, 235, 240, 242 and 251; `decisions/panel.md` items 55, 75, 86, 107, 108, 119, 120, 205 to 208, 222, 225, 228, 233 and 255; `decisions/power.md` items 168 (power LED), 182 (brick jack), 185 and 186 (power board size and form); `decisions/chain.md` item 175 (multi-drop chain cables); `decisions/channel-card-filter.md` item 197 (panel option C); `decisions/system-rules.md` items 118 (jack sizes) and 252 (fader part).

The mechanical contract between the boards, the panels and the frame: what every board layout must fit. Changed only by a confirmed decision (invariant 5 in `ARCHITECTURE.md`).

## Format (decision 59)

Desktop unit. One PCB per channel strip under its own top panel strip; channel input jacks on the passive input module behind the rear panel (decision 62, position: decision 160); front and back aluminium rails cut to length with wedge side cheeks (oak, decision 234), so the top panels slope toward the player (decisions 160, 162); left to right: the channel strips, the master section, the power bay (decision 162); chain ribbons run under the strips between neighbours. Top and rear panels are black FR4 with white legends from the PCB maker.

## Strip envelope (decisions 106, 242)

| Item | Value |
|---|---|
| Strip pitch | 40.0 mm (decision 242; 35.0 before) |
| Top panel strip width | 39.8 mm (0.2 mm gap to the neighbour) |
| Panel material | FR4, 1.6 mm |
| Channel card PCB width | at most 33.0 mm, centred on the strip (its left edge 3.4 mm from the panel's left edge) |
| Control area (between the rails' inner faces) | at most 320 mm deep (decisions 106, 108) |
| Top panel length | control area + 2 × 20 mm on the rails, at most 360 mm (decision 108) |
| Channel card PCB depth | fits between the rails: at most 318 mm (1 mm clearance to each rail; decision 108) |

Sixteen strips are 640 mm wide before the master section. Unit width: 40 mm × channels + 175 mm plus the cheeks (master 140 mm, power bay 35 mm; decisions 162, 242): about 335 mm for the prototype, 815 mm for 16 channels.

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
| BALANCE (pins in front of the shaft; legend at d 96, clear of the fader's rear screw at d 92.5, decision 255) | 107 | 24.5 |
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

Button LEDs sit 5.9 mm behind each plunger. Knobs (decision 208): Thonk T18 push-on, Davies 1900h clone (12 mm at the base, 16 mm tall) on every pot, Mini MXR (19 mm wide, 15.5 mm tall) on CUTOFF; colour by section: CUTOFF dark red, AUX dark blue, the rest black (master: compressor mustard, sidechain forest, AUX sends and returns dark blue). Fader cap (decision 255): printed in PETG (`hardware/mechanical/fader-cap/`), 8 mm across × 11 mm along the travel × 10.7 mm tall, grey on the channels, white on the master. Panel art (decision 207): white stage bars with knocked-out names and flow arrows on the section lines, a scale arc at every pot (RESONANCE 0, 5, 10), condensed legends, all in the legend print. Legend places (decision 233): every button legend hangs from its own cap, baseline 7.5 mm in front of the button's centre (3.5 mm in front of the cap edge), on the channels and the master alike; PFL and BYPASS, with another cap right in front, carry it in the gap between the two caps (6.8 mm); pot legends stay 11 mm in front of the shaft (CUTOFF 14.7). Legend wording as drawn by `panel_render.py` **[proposed]** (the user may adjust it).

## Panel stack (decision 107)

| Item | Value |
|---|---|
| PCB top to panel underside | 10.0 mm, set by the Alpha 9 mm pots (10 mm body) |
| Panel | 1.6 mm FR4; top surface 11.6 mm above the PCB |
| Pots (RD901F-40, RD902F-40) | hold the panel: M7×0.75 bushing 5 mm, washer 0.4 mm and nut 2 mm (4.0 mm of thread used); shaft 6 mm T18 knurled, L = 15 mm from the body face, about 13.4 mm above the panel, push-on knobs (decision 114; parts by decision 208); bushing thread from Alpha's RD902F drawing, confirmed by Thonk support for the Thonk T18 pots (2026-10-09); check the nut fit on the first delivery |
| Fader (prototype: Same Sky PTNS2-6015M-B10 on the channels and the master, decisions 253, 255; product: TT Electronics PS60-1 on the same footprint, decision 252, *recheck slot and cap with its lever*) | body 75 × 9 × 6.5 mm, frame top 6.5 mm above the PCB; screwed to the panel with two countersunk M2 screws, heads flush (holes 71 mm apart), through 3.5 mm spacers; 15 mm lever, 9.9 mm above the panel, 5 mm wide along the travel where it passes the panel; slot 3.0 × 66 mm (0.9 mm free per side, about 0.4 mm per end at the nominal travel, *measure the travel of the delivered faders before the panels are ordered*); 0.6 mm of FR4 between countersink and slot at the top face (*try on a test piece*); the cap floats 1.2 mm above the panel and passes over the screws at both ends of the travel (decision 255) |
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
- Every channel card: one audio header (2×17) and one power header (2×5, decision 224) on the underside, long axis front to back, **pin 1 toward the front**, key on the same side on every card (decision 175). Every card is the same, so the sockets sit at the 40 mm strip pitch (decision 242).
- Header positions (decision 203): behind the fader zone, each header along one card edge where no control pins stand above its body, placed the same on every card; the audio and power headers need not share a line or a depth. The power header stays in front of the master's heatsink zone (less than about 185 mm behind the front rail's inner face, decision 188). Values (decision 205; u from the card's left edge, d from its front edge): power header J503 at the left edge, u 5.0, pin 1 at d 136.8 as before, body d 131.1 to 152.5 (centre d 141.8; one pin pair longer toward the rear than decision 205's 2×4 header, decision 224); audio header J501 at the right edge, u 28.0, centre d 180 (body d 154.0 to 206.0, pin 1 at d 159.7); header band d 116 to 221.
- Master audio header (decision 203): at the same u (from the master card's left edge) and d as the channel card's audio header, same orientation, so its socket follows the last channel's at 37.6 mm (the channel header sits 8.6 mm from its strip's right edge, the master's 29.0 mm from the master's left edge: the master card sits 1 mm inside its panel, a channel card 3.4 mm, decision 242); the cable's last segment keeps the standard 42 mm and bows about 4 mm more, or is crimped shorter (set with the end-segment lengths); on the first section it takes the place of the right end socket, crimped like a card socket.
- Audio cable: multi-drop sections of 34-way flat cable. A standard section has 8 card sockets about 42 mm apart on the cable (the 40 mm pitch plus about 2 mm, so that it bows instead of pulling, decision 242; it was 37 mm at the 35 mm pitch; marked on a crimping guide) and an end socket at each end. The first section's right end plugs into the master; a second section (cards 9-16) joins the first's left end through the coupler board; a free end socket stays unplugged. End-segment lengths: *set at the channel and master layouts*.
- Coupler board (only for more than 8 cards): a small passive PCB with two shrouded 2×17 headers as on the cards, same orientation, pin n to pin n; held in the cable run under the strips by a cable tie or a printed clip, never on the bottom cover.
- Power cable: one multi-drop section per group of 8 cards (decisions 80, 175), 10-way Würth WR-CAB flat cable (decisions 178, 224), a feed socket at the power board and 8 card sockets. Chain 1 feeds the group next to the master (the prototype's cards), chain 2 the far group (full-size module only, decision 185). Chain 1's feed runs under the master section; chain 2's (about 0.5 m) along the rear floor in front of the input modules on printed clips on the bottom rear rail (decision 240), then forward to the power header position (no cross band under the cards). The master card has its own two-socket power ribbon.
- Unused card sockets may stay free: the prototype has one audio and one chain 1 power section with 4 of the 8 card sockets in use. Any card can be unplugged without breaking the chain.
- Crimping (by hand, IDC press or smooth-jawed vise): every socket of a section on the same cable face, stripe along the front edge. At card sockets the cable passes straight through; end sockets may take the strain relief (check the Würth drawing).

## Rear panel and input module (decisions 160, 240, 241, 242)

| Item | Value |
|---|---|
| Rear panel | one black FR4 strip per channel, 39.8 mm wide (as the top panels), 1.6 mm, at 90° to the top panels, flat on the back faces of both rear rails (decision 240); the master section and the power bay have their own rear pieces (decision 162) |
| Rear strip fixing | one M3 screw into a T-nut in the back slot of each rear 2020 rail, the upper and the bottom one (decision 240) |
| Rows (decision 242) | three rows between the rear rails, 19.7 mm apart (NYS216 on flat row boards: 15.5 mm above the board *assumed, measure a sample*, 3.6 mm under it, 0.6 mm between); 58.5 mm of the 62.2 mm clear |
| Channel rear strip (decisions 241, 242) | top row: exhaust (Ventilation); middle row: IN L/MONO and IN R; bottom row: OUT L and OUT R (direct output); each pair side by side, centres 10 mm either side of the strip's centreline |
| Input module (6.3 mm) | two flat passive row boards, one per jack row, each at most about 39.5 mm wide and fixed only by its jack nuts on the rear strip: the input board with the 2x6 box header facing forward (decision 181), the output board with the two direct output jacks; linked by the input cable's third socket (decision 246). Two NYS216 span 39.5 mm over their solder pads, 0.3 mm inside the strip: *measure a sample; the pitch goes to 41 or 42 mm if it does not fit* |
| Why side by side | four jacks stacked on 35 mm strips need 122 mm inside at the rear (slope 16.6°, 142 mm tall) and leave the vents no place (decision 242) |
| Rear inside height | 104 mm at the rear panel: two 20 mm rails and 62.2 mm between them (decision 242; 84 and 41.7 mm by decision 240); *confirm with the module layout and a measured NYS216* |
| Input cable (decisions 99, 180, 181) | self-made 12-way IDC flat cable with three sockets (decision 246), about 200 mm in all **[estimate]**, between the 2x6 box headers; channel card header J1 underneath, long axis along the card between the CV jacks, centre d 279.0, u 16.5 (drawn body d 267 to 291, pin 1 at d 272.7; decision 214, refining 205: pin field centred between the jack courtyards, body in front of the TRIM pot's pin); reach to the input row board's forward-facing header in the middle row **[estimate: within the cable; the input module layout places J3 and reports it]** |

## Frame shape (decisions 160, 240, 242)

- Sloped: wedge side cheeks, flat bottom cover; the rear 104 mm inside between two 2020 rails, the front a single 2020 rail, 20 mm inside (decisions 162, 240, 242), so the top panels tilt about 13.6° toward the player. Unit about 391 mm deep and 124 mm tall at the rear on its feet. Concept model: `hardware/mechanical/cheeks/`.
- Front: no member below the front rail; the bottom cover screws into the rail's bottom slot. Every underside part leaves 3 mm to the cover at its distance (decision 201): near the front only the fader and control pins and SMD parts up to 5.5 mm fit; a 10.5 mm hand-set part needs about 11 mm behind the card's front edge (decision 242's gap, Underside).
- The cards hang from their panels (decision 107): the tilt changes nothing on a board. The cheeks are the same for every channel count.
- Cheeks (decision 234): oak or a similar hardwood, CNC-routed by the user. They do not conduct: bonding wires link the three rails and the bottom cover (`CHAIN.md`, Grounding). Construction **[proposed]**: 18-20 mm thick, grain front to back; one 4 mm deep pocket per rail end, tilted to the panel slope; rails 8 mm longer than the inside width; one stainless M5 × 25 per rail end into the tapped bore (*check the bore of the profile bought*).
- Cheek relief and thickness (decisions 235 and 251, fire): both cheeks are milled 5 mm deep between the rails, from the panel down to the cover, with a lip of about 3 mm along the top edge; no wood, lip included, within 5 mm of a part on 24 V or the raw rails (on a channel card's top side, whose edge is 3.5 mm from the lip and 8.5 mm from the relief floor: raw-rail parts and copper up to 3 mm tall anywhere, taller ones at least 2 mm inside each side edge, decision 251; the lip ends at most 1.4 mm below the panel's underside, *check at the cheek drawing*); wood at least 6 mm thick everywhere. A bare 0.5 mm aluminium sheet, bonded to the frame, on the floor of the right relief.
- *At the frame drawing:* the cheek outline from the final rear inside height; how the flat cover meets the tilted front and bottom rear rails (their undersides rise toward the inside at the front rail's back and the bottom rail's back: about 3.6 mm at decision 240's slope, about 4.7 mm at 13.6° **[estimate]**) **[proposed]**.

## Master section (decision 162)

| Item | Value |
|---|---|
| Width | 140 mm (four strips of the former 35 mm pitch; kept by decisions 242 and 243: the rear needs it), right of the channels; one top panel 139.8 mm wide, at most 360 mm long |
| Master card | at most 138 mm wide and 318 mm deep, hung 10 mm under its panel like a channel card (decision 107); audio header at the channel card's audio header position (same u from its left edge, same d, same orientation), 37.6 mm right of the last channel's (decisions 109, 175, 203, 242) |
| Controls | 14 pots (with BOOTH, decision 245; in line with PHONES LEVEL, x 36 / d 118 in the panel draft, confirmed 2026-12-28), 10 buttons, stereo meter, 5 gain-reduction LEDs, headphone jack; three columns (compressor and sidechain, AUX, master/phones/meter) set at layout |
| Meters | 0805 LEDs under printed bezels as decision 119: 2 × 12 at 6.0 mm pitch, CLIP level with the fader's top travel end, so 9 mm further back than the channels' since decision 233 (deliberate), plus the 5 gain-reduction LEDs (yellow); the PFL-active LED is an 0805 under a bezel window too (decision 170) |
| Rear connectors (decisions 243, 244) | one rear piece 139.8 mm, three rows at 19.7 mm (decision 242), the connectors of the grid 20 mm apart. **[proposed]** layout, as drawn in the cheeks model: at the left the two main output XLRs (male, Neutrik NC3MAV, decision 244, mounted from behind: 25.3 × 25.3 mm, cutout at least 22 mm, two holes of at least 3.2 mm 19.8 × 19.8 mm apart on a diagonal, top left and bottom right seen from behind the mixer (the maker's cutout sketch shows the panel from its inner side, mirrored), front ring 1.1 mm proud of the 1.6 mm panel, from the maker's drawing; drawn so in the model since 2026-12-29), 28 mm apart across the lower two rows, the booth output's two 6.3 mm jacks above them; at the right four columns 20 mm apart: top row SC IN, the ground-lift switch and the exhaust slots; middle row AUX send 1 L/R and 2 L/R; bottom row AUX return 1 L/R and 2 L/R. Seen from the rear L stands on the left. Both XLRs are soldered to one passive board (`hardware/master-xlr`, 54 × 31 mm) about 24 mm behind the rear piece, held by the XLRs' screws and cabled to J701/J702 on the master card (decision 244). How the row boards of decisions 162 and 163 are divided is open (master rear session). Before decision 243: 12 positions in 2 rows × 6, 11 jacks and the ground-lift switch, on two flat passive row boards fixed only by the jack nuts: output board (main L/R, AUX send 1 L/R, AUX send 2 L/R) and input board (AUX return 1 L/R, AUX return 2 L/R, SC EXT, ground lift), each cabled to the master card by one 26-pin ribbon (J603 outputs, J903 inputs and ground lift; decision 163). Needs the NYS216 at most about 17 mm tall above its board: *measure a sample*; if taller, on-edge 2-jack boards as the input module |
| Headphones | panel-mounted 6.3 mm stereo jack, nut on the master top panel, body through a cutout in the master card; Rean NYS230 cabled by a ready-made 150 mm Molex 217797-1031 lead to the KK 1x3 header J751 on the card (decision 169); at least about 90 mm behind the front edge (about 30 mm of depth, to measure on a sample) |
| Regulators | U901, U902 TO-220 on Wakefield 637-10ABPE heatsinks (12.67 °C/W, 25.4 mm below the PCB; LM317 TJ about 112 °C worst case, about 114 °C with the booth output of decision 245, at decision 167's 57 °C air, within the 125 °C rating, decision 174); U903 without a heatsink. On the card's underside, hand-soldered, at least about 190 mm behind the front rail's inner face, where the sloped floor leaves 40 mm below the panel underside (heatsink bottom 37 mm plus 3 mm to the cover; decision 176; figures from before decision 240, which clears them from about d 105-110, zone kept until the master layout; master-only exception to decision 121); ≥ 3 mm from each other, the frame and the cover (live tabs); heatsinks and tabs at least 10 mm inside the card's right edge, preferably near the card's middle, so about 20 mm of air separates them from the power board's parts (decision 188) |
| Power cables | the master's power ribbon and the chain 1 feed cross under the master section in front of the heatsink zone (less than about 185 mm behind the front rail's inner face); no chain cable passes under a heatsink; the master's power header is placed so its ribbon needs no other route (decision 188) |

## Power bay (decisions 162, 185, 186, 188)

| Item | Value |
|---|---|
| Width | 35 mm at the right end (kept by decision 242), with its own top strip (34.8 mm: power LED, logo, no controls) |
| Power LED | on the bay's top strip: 3 mm LED in a Bivar CR-104 clip, Ø4.47 mm (+0.10 / −0.05) hole in the 1.6 mm FR4 (flange 5.3 mm, ring 6.1 mm behind the panel), wired to J103 (decision 168); hole on the strip's centreline about 290 mm behind the front rail's inner face, clear of the rear bracket (decision 188) |
| Power board | small module (decision 185): on edge in the front-to-back plane, 177 × 35 mm, about 138 to 315 mm behind the front rail's inner face, top edge about 5 mm under the panel, bottom edge 3 mm above the cover, rising over the front 47 mm (decision 186); parts side toward the master, parts up to about 17 mm; ribbon headers along the bottom edge, pin 1 toward the front |
| Position across the bay | back face (bracket side) 6 mm from the bay's right edge at the cheek, so the parts end about 10 mm from the master section's edge; back-face copper at least 5 mm from the cheek; nothing touches the cheek (decision 188); the edge is the cheek's outer inside face: the 5 mm relief behind it holds the shield (decision 235) |
| Fixing | hangs from the bay's top strip on two brackets only, no fixing to the rear strip (decision 186); panels only, nothing on the cheeks; insulating hardware keeps PGND off the frame (invariant 8). Brackets printed in UL 94 V-0 PETG (decision 235), inverted L: vertical leg on the back face with a vertical slot, M3 from the parts side through H1/H2 into a heat-set insert; horizontal leg about 4 mm thick in the 5 mm gap above the board; one M3 button-head screw (ISO 7380) per bracket through the top strip on its centreline, about 309 mm (H1) and 144 mm (H2) behind the front rail's inner face, plus a printed anti-twist peg (decision 188); bracket drawing and the strip's holes *with the panel drawing* |
| Rear strip | brick jack Kycon KPJX-PM-4S (flange 25.2 × 14.2 mm, two M2.5 self-tapping screws 19.0 mm apart, about Ø13 hole, body 9.9 mm; decision 182) and power rocker (decision 157, cutout 19.2 × 12.9 mm for a 0.8-1.2 mm panel, 19.4 mm for 1.3-2.0 mm), upright side by side, 8.2 mm either side of the strip's centreline, on the bottom jack row (17.9 mm below the middle of the span between the rear rails; decision 250); 46 round exhaust holes above them (Ventilation); the board's rear edge ends about 25 mm in front of the strip: *check the rocker tabs with their receptacles on the frame* |
| Logo | SYNTSAMIX wordmark with speed trails (decision 207) on the bay's top strip, legend print, reading from the front, 120 mm long (letters 13 mm), from about 30 mm behind the strip's front end, clear of the rail screws, the power LED, the bracket screws and the anti-twist peg of decision 188 (its position to be fixed with the strip drawing) **[proposed]** (placement); smallest size 70 mm (footprints from `hardware/channel-card/scripts/logo_a.py`) |
| Module sizes | the prototype's small module for up to 8 channel cards (master and chain 1, decision 185); a full-size module with chain 2 after the prototype measurement; same bay and ribbons |

## Underside and bottom cover (decisions 121, 201)

| Item | Value |
|---|---|
| Underside parts | the chain headers (decision 175); hand-set parts (trimmers, jumper headers; decision 112), at most 10.5 mm below the PCB's bottom face; on a board whose assembly tier places both sides (today the channel card, decision 194) machine-placed SMD parts up to 5.5 mm tall anywhere, under the fader too, clear of through-hole pins (decision 201) |
| Gap to the cover | every underside part leaves at least 3 mm to the bottom cover at its distance d (decision 201); the gap below a card's bottom face is about 10.8 mm + 0.24 × d (d from the card's front edge: about 27 mm at d 70, 44 mm at d 140, 78 mm at d 279; decision 242, scaled from decision 240's 9.7 mm + 0.18 × d) **[estimate until the frame drawing]** |
| Channel card items (decision 201) | input header J1 underneath, u 16.5 / d 279.0 (decision 214, see Rear panel and input module); regulators U501/U502 underneath under the fader, d about 62 to 79, facing the cover **[proposed until the layout rechecks copper and heat, decisions 110, 204]** |
| Header band | across the whole card width over each header's length plus 15 mm front and back (decision 175): only the headers and SMD parts up to 5.5 mm, at least 2 mm from each header's shroud; no hand-set parts (decision 201); the cable runs below at the sockets' depth |
| Bottom cover | metal, perforated as the air intake (decision 167) with round holes of at most 3 mm, preferably Ø2 at 3.5 mm pitch (decision 235); detachable, a few captive or quarter-turn screws: at the rear into the bottom rear rail (decision 240), at the front into the front rail's bottom slot (decision 162); off without touching side cheeks, cards or feet |
| Feet | on the side cheeks or the rails, not on the cover |
| Inside height | 20 mm at the front rail, 104 mm at the rear panel (decisions 162, 240, 242); the channel card layout checks header, socket and cable depth against the inside height at the header distance (decision 175) |

## Ventilation (decisions 167, 223, 242, 250)

| Item | Value |
|---|---|
| Principle | passive, no fan on the prototype; design point: inside air 22 K above room temperature (57 °C on a 35 °C stage), up to 8 cards; parts and heatsinks checked at 57 °C air |
| Intake | perforated bottom cover, holes at most 3 mm (decision 235) |
| Exhaust, channel rear strip | the top row (decision 242): nine routed slots 2 × 15 mm at 4 mm pitch, the first 2.9 mm from the strip's left edge, 2 mm bars, running along the span between the rails: about 2.7 cm² (four 2 × 30 mm slots beside the jack nuts, 2.4 cm², before); *press on a real strip at delivery* (strength estimate in the record of decision 242) |
| Exhaust, master and bay | master: nine slots 2 × 15 mm in the top row at the right, about 2.7 cm² **[proposed]** (decision 243; about 3 cm² assumed before); bay: 46 round holes of 3.0 mm at 4.5 mm pitch, staggered in seven rows of 7 and 6 above the brick jack and rocker, the first row's edge 2 mm below the upper rear rail, about 3.2 cm² (decision 250; about 1.2 cm² around the parts before); *press on a real strip at delivery*; slots only at least 15 mm in plan from any part on 24 V or the raw rails (decision 235) |
| No openings | cheeks, top panels (spills) |
| Estimate | rise about 22 K (prototype), 24 K (8 cards), 26 K (16 cards) **[estimate]** with the channel HPF, BALANCE, the booth output (decision 245), wooden cheeks (decision 234), the bay's 46 holes (decision 250) and the 40 mm strips and 104 mm rear of decision 242, `tools/heat_budget.py` (rerun 2026-12-29; 22 / 25 / 27 K before decision 250); at the design point for the prototype, over it from 8 cards, and the design point stays with the vents until the prototype is measured (decision 223) |
| Measurement | prototype: probe at the master heatsinks and over the middle channel card, one hour with every LED lit; full-size cooling decided after it |
| Check | the row boards and jack bodies must not cover the slots: in the model the top row is clear of both; recheck at the input module layout |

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
4. *Strip pitch against a measured NYS216 (decision 242):* 40 mm if two jacks side by side fit the 39.8 mm strip (39.5 mm over the pads on paper), otherwise 41 or 42 mm; the same sample gives the jack's height, which sets the row pitch and the 104 mm
4a. *Master rear (decision 243):* the division of the row boards (the XLR board's top edge leaves about 2 mm to the booth row board with the assumed NYS216 height), and the rear legends' wording (preliminary in the cheeks model)
4c. *Vertical jacks (decision 248, 2026-12-28):* the rear 6.3 mm jacks are the HOOYA PJ-612G, whose board stands upright about 24.2 mm behind the rear panel (the NC3MAV's 24.0 mm). The rows above (Rows, Input module, Rear connectors) still describe the NYS216 on flat row boards. To settle after the samples: one upright board per input module and one for the master's rear **[proposed]**; item 4 then needs no NYS216 (two PJ-612G span 35.8 mm in the 39.8 mm strip); whether the 19.7 mm row pitch and the 104 mm rear, set by the NYS216's height on flat boards (decision 242), stay as they are (the body is 15.8 mm square); panel holes about 9.7 mm for the 3/8"-32 bushing in place of 11.4 mm; that an upright board leaves the exhaust rows open
4b. *Booth output (decisions 243, 245):* circuit and the knob's place settled (a TRS pair, own BOOTH knob in line with PHONES LEVEL); open: which rear board carries the two jacks, with the rear boards of 4c
5. *Wooden cheeks (decision 234):* the user's confirmation of the rail pockets and screws (fire rules, relief and shield settled by decision 235)
