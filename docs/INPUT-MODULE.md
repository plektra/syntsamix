# Input module interface

Status: **[confirmed]** by the user (decisions 62, 67, 68, 99, 105, 160, 180, 181, 241 and 242; the pinout below by decision 181). Decision 241 (2026-12-27) puts the balanced direct output in the prototype scope and decision 242 sets the frame for it (40 mm strips, the jacks two by two); the output's circuit is confirmed (2026-12-28) and drawn on the channel card and on the module's output board (decision 246; both module boards are redrawn after decision 248's jack samples). Decision 261 (2026-12-31) grounds an empty input at its jack.

The channel card carries no input jacks. Its input sockets connect to a small **input module** that holds the connectors. The module options are interchangeable:

| Module | Connectors | Mono handling | Status |
|---|---|---|---|
| `input-module-6p3` | 2x 6.3 mm TRS in (L/MONO, R) and, by decision 241, 2x 6.3 mm TRS direct out (L, R) | R jack switch contacts normal L to R; L jack switch contacts to AGND (decision 261) | Prototype |
| `input-module-3p5` | 2x 3.5 mm stereo switched jacks | Same as 6.3 mm | Backlog |
| `input-module-dsub` | One DB-25 carrying several channels (common 8-channel analog pinout), cables to each card's header | Jumper or switch per channel | Backlog |

The module is passive: connectors, normalling and nothing that needs power. The input receiver (a TL072 difference amplifier, G = ½, decision 143; the AD8273 before it), its protection, the AC coupling and the trim stay on the channel card, so every module gets the same hot-level handling (up to ±12 V peak, decision 25). Input impedance seen by the source (decision 143): 20 kΩ on each hot pin (L+, R+) and 30 kΩ on each cold pin (L−, R−); a mono source normalled to both hot pins sees 10 kΩ, which any line output or Eurorack module drives.

## Input header: 12 pins, 2x6 shrouded box header, 2.54 mm (decision 181)

| Pin | Signal | Notes |
|---|---|---|
| 1 | DO_L | Pre-fader direct output, left (decision 241). From U301 through 100 Ω on the card |
| 2 | AGND | |
| 3 | L+ | Hot, left (or mono) |
| 4 | L− | Cold, left. Tied to AGND at the jack sleeve for unbalanced sources |
| 5, 6, 7, 8 | AGND | Ground between the two channels |
| 9 | R+ | Hot, right. Carries L+ when the module normals mono |
| 10 | R− | Cold, right. Carries L− when the module normals mono |
| 11 | AGND | |
| 12 | DO_R | Pre-fader direct output, right (decision 241). From U301 through 100 Ω on the card |

- Standard two-row numbering: odd pins on the key-slot row. On the flat cable conductor n is pin n, so the order across the cable is DO_L, AGND, L+, L−, four AGND, R+, R−, AGND, DO_R: each hot/cold pair sits between grounds.
- **Empty input (decision 261):** the L/MONO jack's tip and ring switch contacts go to AGND, so with no plug L+ and L− are grounded, and R+ and R− with them through the normalling. This keeps the direct output, whose pins 1 and 12 lie beside pins 3 and 10, from coupling into an open input at full trim (`simulation/input-loop/`). On the module, keep DO_L and DO_R conductors at least 1 mm from the input conductors or with AGND between them, except at the header's own pins **[proposed]**, as on the channel card. A later module type with switched jacks does the same **[proposed]**.
- **Misplug rule** (on the channel card's J1; on the module's own header pins 3 and 4 are tied to AGND while the L jack is empty, and pins 9 and 10 while both are, accepted by decision 261 because no 2x4 power socket is left in the mixer)**:** since decision 224 the power-ribbon socket is a 2x5 (`CHAIN.md`): it enters the 2x6 shroud, but its key holds it half a pitch off the pins, so it cannot mate (dry-fit one on delivery). The pinout was made for the former 2x4 power socket and is kept as it is, as a second safeguard: a 2x4 socket fits into the 2x6 shroud, but its key holds it centred on pins 3-10: V− on 3-4, PGND on 5-8, V+ on 9-10. With this pinout the rails reach only L± and R±, where the receiver sees them through its 20 kΩ / 30 kΩ legs (about 1 mA; the header pins go only into the 10 kΩ RFI resistors and the ESD TVSs of decision 210, whose standoff of at least 22 V keeps them off at the raw rails), so no rail is shorted. PGND then lands on AGND pins 5-8: a second PGND–AGND join against the single-join rule of `CHAIN.md` (Grounding), accepted because it lasts only as long as the fault. Any pinout change keeps pins 3, 4, 9 and 10 for signals that tolerate the raw rails through at least 20 kΩ, and any clamp on these pins on the card tolerates the raw rails indefinitely (TVS standoff at least 22 V; no diodes to the regulated rails ahead of the 10 kΩ). A Eurorack power socket is a 2x5 like the mixer's own and cannot mate either; the 2x6 socket cannot mate the 2x17 audio, 2x13 rear or 2x5 power headers.
- The cutoff CV jack is not on the input module: it belongs to the filter section on the channel card (decision 67).
- DO_L and DO_R carry the stereo pre-fader direct output (reserved by decision 68, in the prototype scope by decision 241): post-filter, the PFL and meter tap, for multitrack recording. Impedance-balanced like the AUX sends (confirmed 2026-12-28): on the card a 100 Ω build-out resistor per side from the pre-fader buffer; on the module the jack's tip on DO_L or DO_R, its ring through 100 Ω to AGND, its sleeve on AGND, so the module stays passive. The direct output jacks sit on the input module, in the row below the input pair (decision 242).
- Connector on both boards: Adam Tech BHR-12-VUA (`SX-CONN-024`), straight, through-hole, holes 1.02 mm, 3 A per contact, no latches. Drawing BHR-XX-VUA: outer 22.86 × 8.80 mm, 9.10 mm tall, key slot 4.50 mm wide centred on the odd-pin side; check the KiCad footprint against it.
- The jack sleeves and the D-SUB shell connect to AGND through the module's AGND pins, matching the grounding rules in `CHAIN.md`.
- ESD (decision 210): the module stays passive, with no clamps. The channel card clamps L+, L−, R+ and R− at J1 with bidirectional TVSs to AGND (standoff at least 22 V, the same part on both legs), ahead of the RFI resistors; every future module type relies on the same. DO_L and DO_R are clamped on the card by diodes to ±15 V on the jack side of the 100 Ω (D304-D307), as the CV OUT jack.

## Cable (decisions 99, 180, 181, 246)

The channel card and both module boards carry the 2x6 box header. They are linked by a self-made 12-way IDC flat cable wired 1:1 (pin n to pin n):

| Item | Part |
|---|---|
| Flat cable | Würth WR-CAB 63911215521CAB, 12-way, 1.27 mm, 28 AWG, 1 A, UL 2651 (`SX-WIRE-006`); one 1 m piece makes about five cables |
| Sockets | Adam Tech FCS-12-SG IDC, 2x6, 1 A per contact (`SX-CONN-025`), three per cable (decision 246): channel card at one end, input board mid-cable, output board at the other end; on the output board pins 3, 4, 9 and 10 are open, on the input board pins 1 and 12; red conductor at pin 1, pressed with the chain cables' tool (decision 175); no strain relief needed |
| Length | about 200 mm for the whole cable **[estimate]** until the module layout (two sockets and 150 mm or less if decision 248's one upright board is confirmed); channel card header J1 underneath, along the card between the CV jacks, centre d 279.0, u 16.5, about 39 mm in front of the card's rear edge (decision 214, `MECHANICAL.md`); reach to J3 on the input row board **[estimate: within the cable]**: open until the input module layout places J3 and reports it |
| On delivery | press one three-socket test cable first (the FCS drawing names no cable pitch or gauge, nor mid-cable use) and check it 1:1 with a meter; dry-fit a 2x5 power socket in the shroud once to confirm it sits half a pitch off and cannot mate (decision 224) |
| Former parts | the ready-made Molex 217796-1101 (decision 179) and the hand-crimped KK cable (decision 99) are no longer used |

Jack change (decision 248, 2026-12-28): the jacks are the vertical HOOYA PJ-612G, so the module's board stands upright behind the rear strip; one board in place of the two row boards is **[proposed]**, and until it is confirmed the text below still describes the row boards of decision 242.

Module position (decision 242, `MECHANICAL.md`; replaces the on-edge module of decision 160): the 6.3 mm module is two flat row boards between the two rear rails (62.2 mm clear), the input board (IN L/MONO, IN R, the 2x6 header) in the middle row and the output board (OUT L, OUT R) in the bottom row, the jacks of a row side by side 20 mm apart, each board fixed only by its jack nuts on the rear strip; the top row is the strip's exhaust. The input cable's third socket carries DO_L, DO_R and AGND to the output board (decision 246).

Part numbers and dimensions come from the Adam Tech and Würth drawings (checked 2026-10-18). A module with a socket that plugs straight onto the card is not allowed: it would fix the module position and rule out cabled modules such as the D-SUB bundle.
