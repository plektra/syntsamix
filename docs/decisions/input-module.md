# Input module decisions

The passive input module (`hardware/input-module-6p3`) and its header interface (`docs/INPUT-MODULE.md`).

Current rulings (decision 154): each entry says what holds now, with later refinements folded in. The full text (sources, rationale, rejected options) is in `record/input-module.md` under the same number; read it when a figure or source is needed or before reopening a decision. Numbers are global and never reused. Text marked **[proposed]** still needs the user's confirmation.

## Decisions

21. Mono input by L/MONO jack normalling (L alone feeds both sides); no panel mono switch
62. Input jacks live on a separate passive input module cabled to a header on the channel card (`INPUT-MODULE.md`); mono normalling happens on the module. The prototype builds the 6.3 mm module; 3.5 mm and D-SUB modules come later. Receiver, protection, AC coupling and trim stay on the channel card. The 6.3 mm module is two flat row boards, inputs above direct outputs, jacks two by two (242; on edge with stacked jacks before, 160)
67. The cutoff CV jack is on the channel card's filter section, not the input module
68. Input header: since 181 a 2x6 shrouded box header (12 pins); DO_L and DO_R reserved for a stereo pre-fader direct output (in the prototype scope since 241)
99. Both boards carry male headers linked by a 1:1 cable; since 181 a self-made IDC flat cable, since 246 with a third socket for the output board
105. Header signals: two balanced pairs (L±, R±) with AGND between and around them, DO_L and DO_R reserved; pin numbers since 181
179. Ready-made Molex 217796-1101 input cable: replaced by the IDC flat cable (180, 181)
180. Input cable a self-made IDC flat cable on shrouded box headers instead of the Molex lead of 179 (cost, about €4 per channel); the 6.3 mm jacks stayed the Rean NYS216 (132) then and are the HOOYA PJ-612G since 248; parts and pinout in 181
181. Input header and cable (refines 68, 99, 105, 179, 180): Adam Tech BHR-12-VUA 2x6 shrouded box header on both boards (SX-CONN-024), no latches; cable Würth WR-CAB 12-way 28 AWG (SX-WIRE-006) with an Adam Tech FCS-12-SG IDC socket at each end (SX-CONN-025; a third socket and more length since 246), 150 mm, 1:1, red conductor at pin 1. Pinout 1 DO_L, 2 AGND, 3 L+, 4 L−, 5-8 AGND, 9 R+, 10 R−, 11 AGND, 12 DO_R, so a 2x4 power socket forced into the shroud puts its rails on signal pins only. On delivery: press a test cable, dry-fit a power socket
246. Output board and its link (refines 62, 99, 181, 241, 242): the direct output jacks sit on the module's second board, its own KiCad project in the input module's folder (`output-board-6p3`: J4 OUT L, J5 OUT R, ring resistors R1/R2, header J6). The input cable gets a third FCS-12-SG socket, pressed 1:1: channel card at one end, the input board mid-cable, the output board at the other end, so the output board carries its own BHR-12-VUA header and takes DO_L, DO_R and AGND from the cable (pins 3, 4, 9 and 10 stay open there; on the input board pins 1 and 12 stay open). No new part type and nothing soldered between the boards. Ring resistors as a through-hole 100 Ω 1 % part (SX-R-124), so both boards stay hand-soldered; cable length **[estimate: about 200 mm, set at the layout]**; the cable table of `docs/INPUT-MODULE.md` follows in /system (248: the jack is now the vertical HOOYA PJ-612G; one upright board without the output board and third socket **[proposed]**)
