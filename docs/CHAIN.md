# Chain interface

Status: **[confirmed]** by the user. Decisions behind this file: `decisions/chain.md` items 38 to 42, 97, 98, 101, 153, 175, 178, 192, 224 and 259; `decisions/system.md` items 30, 66 and 216; `decisions/mechanical.md` item 162 (feed entry); `decisions/power.md` item 185 (module sizes).

Every channel card has one audio and one power connector, each on a multi-drop flat cable that passes under all the cards with a socket at each card (decision 175). The audio cable comes in standard sections of 8 cards joined by a passive coupler board; the power cable is one section per group of 8 from the power board. The master card has one copy of each connector and sits at one end of the chain (the right end, decision 109). Any card can be unplugged without breaking the chain. Pin numbers follow the IDC convention: on the flat cable, pin n lies next to pin n+1, and pin 1 is on the red stripe.

## Audio ribbon: 34-pin IDC (2x17), shrouded and keyed

Pattern: ground on every odd pin, signal on every even pin, so each signal has a ground conductor on at least one side and every pair of signals is separated by a ground.

| Pin | Name | Pin | Name |
|---|---|---|---|
| 1 | AGND | 2 | MAIN_L |
| 3 | AGND | 4 | MAIN_R |
| 5 | AGND | 6 | COMP_L |
| 7 | AGND | 8 | COMP_R |
| 9 | AGND | 10 | AUX1_L |
| 11 | AGND | 12 | AUX1_R |
| 13 | AGND | 14 | AUX2_L |
| 15 | AGND | 16 | AUX2_R |
| 17 | AGND | 18 | CUE_L |
| 19 | AGND | 20 | CUE_R |
| 21 | AGND | 22 | SC |
| 23 | AGND | 24 | SC_ENV |
| 25 | AGND | 26 | FLT1_L |
| 27 | AGND | 28 | FLT1_R |
| 29 | AGND | 30 | FLT2_L |
| 31 | AGND | 32 | FLT2_R |
| 33 | AGND | 34 | PFL_ACT |

Signal definitions:
- **MAIN, COMP, AUX1, AUX2, CUE (L/R):** current-summing buses. Each channel card drives them through a series resistor; the master card holds the virtual-earth summing amplifier for each. Each channel drives every bus through 22 kΩ; the master's summing amplifiers use 22 kΩ feedback, so each channel sums at unity gain (decisions 74 and 79).
- **SC:** sidechain bus, mono. A channel with SC send on adds (L+R) through resistors, tapped pre-fader and pre-mute; the master sums it like the audio buses.
- **PFL_ACT:** logic, active low, open-collector (wired-OR). Pulled up on the master card, which reads it to switch the headphones and to enable the beat LED (decision 216); any channel with PFL pressed (or the master's SC listen button) pulls it to PGND (decision 98), so the LED and pull-up current returns through the power ribbons, not AGND. Placed at the cable edge, away from the audio buses in use, with the idle FLT lines (decision 192) as a buffer.
- **SC_ENV:** ducking envelope (decisions 66 and 97), a negative control voltage driven by the master card at low impedance (feedback taken after its series resistor): 0 V = no ducking, −1 V = 10 dB of gain reduction at the channel VCA; the master's DEPTH sets the peak, 0 to −4 V (0 to 40 dB). A Schottky clamp on the master keeps it below about +0.3 V. A channel card (or AUX return) with DUCK on loads it with 30 kΩ (decision 153) into a virtual earth; with DUCK off it draws nothing. The scale does not depend on the fader position or the number of cards ducking.
- **FLT1, FLT2 (L/R):** two stereo filter buses, reserved (decision 192; formerly SPARE2 to SPARE5), not used on the prototype. Current-summing buses like MAIN: a channel card reaches them through 22 kΩ and the free throws of its bus assign switch (CD4052B U302), which its solder jumper keeps unselected by default. Until the master has summing amplifiers for them it ties each to AGND through 100 Ω. No other driver may be put on these lines (the switch pins must stay within about −6.2 V to +5 V).

## Power ribbon: 10-pin IDC (2x5), shrouded and keyed (decision 224)

| Pin | Name |
|---|---|
| 1, 2, 3 | V- (negative rail, about -20 V nominal; unregulated in general, from the power board's non-isolated converters on the prototype, decision 100) |
| 4, 5, 6, 7 | PGND |
| 8, 9, 10 | V+ (positive rail, about +20 V nominal; unregulated in general, from the power board's non-isolated converters on the prototype, decision 100) |

- Pin 1 (red stripe) is the negative rail, the same habit as Eurorack, so the stripe always marks "negative".
- **This is not a Eurorack power connector, although it has the same size** (decision 224, replacing the size rule of decision 41). The pinout differs (Eurorack: −12 V on 1-2, ground on 3-8, +12 V on 9-10) and the rails are about ±20 V. A Eurorack module plugged onto this cable, or a card plugged onto a Eurorack bus, joins a rail to ground through pins 3 and 8, and a module would see up to ±20 V on parts made for ±12 V. The cable is inside the closed unit; the user documentation carries a warning, and every board prints "±20 V, NOT EURORACK" in the silkscreen beside its power header.
- The power board, the master card and every channel card use this one header, socket and cable type; the master's own ribbon has the same pinout.
- The 2x6 input header (`INPUT-MODULE.md`, decision 181): a 2x5 socket enters its shroud, but the key holds it half a pitch off the pins, so it cannot mate (to confirm by a dry fit on delivery). The input header's pinout, made tolerant of the raw rails for the former 2x4 socket, stays as it is.
- Current per rail (decision 96, `tools/system_power_budget.py`): a channel card draws about 149 mA typical, 294 mA worst case on +15 V; the sizing figure for shared parts is 234 mA per card (rerun 2026-12-28 with the channel HPF of decision 217, BALANCE of 227 and the direct output of 241 as drawn; current figures in `ARCHITECTURE.md`). Power is injected in groups of 8 cards (decision 80): the power board (decision 81) has one power header for the master card and one per group of 8 cards: the small module (the prototype, up to 8 cards, decision 185) has two, master and chain 1 (cards 1 to 8); the full-size module adds chain 2 (cards 9 to 16). Each rail has three conductors (decision 224): with a full group of 8 each carries about 0.62 A (sizing figure; 0.78 A at worst case), with the prototype's 4 cards 0.31 A (0.39 A at worst case); the master's ribbon about 0.21 A at worst case. Chain 1 is the group next to the master; each chain is one multi-drop power section, its feed socket on the power board and a socket at each card of the group (decisions 162, 175, routing in `MECHANICAL.md`), so each card's socket contacts carry only that card's current (about 0.10 A at its worst case) and the cable conductors and the feed socket carry the group's. The power board comes as a module in the power bay in two sizes, the small one built for the prototype and the full-size one designed after the prototype cards are measured (decisions 96, 185), both with this pinout. The IDC headers, sockets and cable must be rated at least 1 A per contact (socket and Würth WR-CAB flat cable: 1 A, with no derating figure, decision 178): a full group of 8 uses 62 % of that at sizing and 78 % at worst case, which is the margin for the inside air of about 60 °C. The audio cable passes all cards, its sections joined by the coupler board.

## Grounding

- AGND (audio ribbon) and PGND (power ribbon) are separate all along the chain and join at **one point only: the master card** (net tie NT901), at DC and in the audio band; the per-card 2.2 nF ESD capacitors of decisions 210 and 212 (below) aside. Power enters at the power board (decisions 80 and 81), which feeds the master card and each chain through separate power ribbons; PGND from every ribbon returns to the power board and reaches AGND only through the master card's star point.
- The supply feeding the power ribbons must have a DC output that floats from mains earth (a Class II brick on the prototype; decision 101). PGND is earthed nowhere except through the master card's star point and the ground-lift switch. The mixer then floats from mains earth and takes its reference from connected gear, normally through the balanced outputs.
- On a channel card, the regulator input capacitors return to PGND; the regulators' reference and all audio circuits use AGND.
- Keep ground current on channel cards small: LEDs and logic return to PGND, not AGND (this includes the PFL_ACT drivers and the button pull-downs, decision 98); op amps run rail to rail, so their supply current does not flow in ground.
- Jack sleeves connect to their own card's AGND. FR4 panels do not conduct, so jacks never touch the frame.
- A patch cable between two channel cards' cutoff CV jacks (CV OUT into another card's CV IN, decision 165) joins their AGNDs in parallel with the audio ribbon's grounds. This is allowed: AGND to AGND inside the unit, a DC control signal (decision 166).
- The master's rear jacks sit on two passive row boards; their sleeves reach the master card's AGND through the ground conductors of ribbons J603 and J903 (decision 163). The main output XLRs sit on their own passive board: pin 1 and the shell contact are joined there and reach AGND through the leads to J701 and J702; the shells never connect to the frame, so no cable shell bypasses the ground lift (decision 244).
- The metal frame (the three rails, decision 240, the metal bottom cover and any cheek shield, linked to each other by bonding wires because the side cheeks are wood, decision 234) is bonded to the system star point at the master card only, through a ground-lift switch (lifted position: frame connected through a small resistor and capacitor). That bond also carries a discharge into the frame (a hand on a rail or panel screw): J903 pins 25/26 keep only ground pins beside them, and the lift capacitor stays large against the frame's own capacitance (decision 210).
- ESD (decisions 210, 212): every card has two 2.2 nF C0G 50 V capacitors (SX-C-009) between its AGND and PGND planes (one near the panel controls, one near the chain headers), so both grounds rise together during a discharge. They pass no meaningful audio-band current (about 3.6 kΩ each, 1.8 kΩ per card at 20 kHz; a few mV between the grounds drive only µA); the DC and audio-band join stays at the star point.
- Decoupling (decision 259): on a channel card no other capacitor joins AGND and PGND directly. A decoupling capacitor returns to the ground its supply is referred to (+15 V, −15 V: AGND; +5 V and the raw rails: PGND). A chip whose ground pin is on the other ground (the switch chips: +5 V supply, AGND) is fed through a series resistor of about 1 kΩ, with its capacitor to its own ground pin. Two exceptions: C511 at the 78L05 input, behind 300 Ω, and the meter comparators (+15 V supply, ground pin on PGND), whose capacitors C410/C411 return to AGND without a resistor. The master card holds the star point and is not limited.

## Placement

Where the headers sit on each card, how the sections are built and where the coupler goes: `MECHANICAL.md`, Chain headers (decisions 109, 175).

## Points still open

- Connectors chosen: box headers Würth WR-BHD 61203421621 (2x17, audio; decision 117) and 61201021621 (2x5, power, 3 A per contact at 25 °C, `SX-CONN-031`; decision 224), PCB holes 1.1 mm; power ribbon IDC socket Würth 61201023021 (2x5, 1 A per contact, no conditions stated, `SX-CONN-032`). Cable parts: audio IDC socket Würth 61203423021 (2x17, 1 A per contact, `SX-CONN-023`) and Würth WR-CAB flat cable, 28 AWG, 1.27 mm, 1 A max (34-way 63913415521CAB `SX-WIRE-004`; power 10-way 63911015521CAB `SX-WIRE-007`; decisions 178, 224). The 8-way parts of decisions 100 and 178 (61200821621, 61200823021, 63910815521CAB) are no longer used. Checked 2026-12-10 (`part-facts`, Würth datasheets 61201021621 AnM 002.001 2026-08-30, 61201023021 MPI 002.000 2022-08-30, 63911015521CAB AnMa 002.004 2026-08-21): ratings as the 8-way parts; the header's rating holds at 25 °C and may be lower above; no derating curve for any of them; the socket sheet names no cable gauge and does not say whether the socket can sit mid-cable (as found for the 2x17 socket on 2026-10-17). A search for a higher-rated socket and cable the same day found no pair with a maker-stated 1.5 A per conductor at 60 °C (3M D89: 1.25 A on 28 AWG, 1.5 A on 26 AWG at a 30 K rise, but no 1.27 mm flat cable with a maker rating above 1 A), which is why the ribbon got a third conductor per rail instead. On delivery of the first sockets: check that the cable passes straight through (mid-cable use) before crimping a section, and dry-fit a 2x5 socket in the 2x6 input header to confirm it cannot mate. On the first full group of 8: measure the feed socket's temperature rise at the group's real current.
- Coupler board (decision 175): two shrouded 2x17 headers as on the cards, pin n to pin n, same orientation; drawn before the first build of more than 8 cards.
