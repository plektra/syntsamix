# Decision index

The decision log, split by area and kept in two tiers (decision 154). Read this index, then the area file for the work at hand: the area files hold the current ruling of each decision, short and with refinements folded in. `record/<area>.md` holds the full text of every decision (figures, sources, simulations, rejected options) under the same number; read it when a decision's figures or sources are needed or before reopening it. Every decision keeps its global number (referenced elsewhere as "decision N" or "item N"); numbers are never reused.

| File | Area |
|---|---|
| [system.md](system.md) | System scope, signal levels, buses, cross-board functions |
| [chain.md](chain.md) | Chain between cards: ribbons, chain lines, power distribution and sizing, grounding |
| [system-rules.md](system-rules.md) | Project-wide rules: jack sizes (118), RoHS (122), shared jack part (132), cost principle (135), REACH (213) |
| [channel-card.md](channel-card.md) | Channel card |
| [channel-card-filter.md](channel-card-filter.md) | Channel card: filter section (ladder, HPF resonance, cutoff CV) |
| [channel-card-parts.md](channel-card-parts.md) | Channel card: part and mechanical choices (110-115, 117, 161, 229, 253) |
| [input-module.md](input-module.md) | Input module |
| [master-card.md](master-card.md) | Master/compressor card: scope and part choices (125: DRV135, 150: hand-soldered ICs) |
| [master-card-sheets.md](master-card-sheets.md) | Master/compressor card: sheet implementations (87-95, 103, 104, 126-128, 131, 138, 144, 146-149, 163, 172-174, 177, 199, 221, 226, 237) |
| [power.md](power.md) | Power board |
| [mechanical.md](mechanical.md) | Frame, strip envelope, rear, underside, master section, power bay, heat, fire safety |
| [panel.md](panel.md) | Top panels: strip arrangement, panel stack and fixing, buttons, meters, knobs, panel art |
| [process.md](process.md) | Tools, part numbering, licensing, test points, assembly, workflow (availability notes in the record) |

## Rules

- **Confirmed** decisions were agreed by the user; ask before changing one. Text marked **[proposed]** inside a decision still needs confirmation.
- New decision: next free number. Append the full text to `record/<area>.md` and a short ruling (what holds now, at most a one-clause reason) to `<area>.md`, plus one row here. A decision that refines another says so ("refines item N") and rewrites the refined entries in the short file to the new state; the record entries of earlier decisions are not edited. Run `python3 tools/check_decisions.py` afterwards.
- Interface documents are contracts between boards: `docs/CHAIN.md` (ribbons), `docs/INPUT-MODULE.md` (input header), `docs/MECHANICAL.md` (strip envelope, panels, frame). Change them only through a confirmed decision.

## All decisions

| # | Decision | Status | File |
|---|---|---|---|
| 1 | Purpose: live mixer for synths and instruments | confirmed | [system](system.md) |
| 2 | Modular by design | confirmed | [system](system.md) |
| 3 | Prototype: 4 stereo channels | confirmed | [system](system.md) |
| 4 | Channel feature set | confirmed | [channel-card](channel-card.md) |
| 5 | Compressor with routable sidechain | confirmed | [master-card](master-card.md) |
| 6 | Sidechain filter is an LPF | confirmed | [master-card](master-card.md) |
| 7 | 24 dB/oct ladder LPF with resonance | confirmed | [channel-card-filter](channel-card-filter.md) |
| 8 | Channel HPF dropped from the prototype | replaced by 217 (2026-12-09) | [channel-card-filter](channel-card-filter.md) |
| 9 | Filter part SSI2144, AS3320 fallback | confirmed | [channel-card-filter](channel-card-filter.md) |
| 10 | KiCad with its MCP server | confirmed | [process](process.md) |
| 11 | Specification before implementation | confirmed | [process](process.md) |
| 12 | Filter gain structure: hot drive plus bypass | confirmed | [channel-card-filter](channel-card-filter.md) |
| 13 | Dedicated compressor bus | confirmed | [system](system.md) |
| 14 | Stereo AUX, mono-capable | confirmed | [system](system.md) |
| 15 | Headphone output on the master | confirmed | [master-card](master-card.md) |
| 16 | L/R filter tracking: offset trim and tempco resistor | confirmed | [channel-card-filter](channel-card-filter.md) |
| 17 | Fixed maximum Q current | confirmed, refined (200: jumper) | [channel-card-filter](channel-card-filter.md) |
| 18 | Resonance bass-loss compensation | confirmed | [channel-card-filter](channel-card-filter.md) |
| 19 | Fader controls a VCA | confirmed | [channel-card](channel-card.md) |
| 20 | Per-channel cutoff CV input | confirmed, refined | [channel-card-filter](channel-card-filter.md) |
| 21 | Mono via L/MONO jack normalling | confirmed, refined (261: empty input grounded at the L jack) | [input-module](input-module.md) |
| 22 | No balance/pan control | replaced by 227 (2026-12-19) | [channel-card](channel-card.md) |
| 23 | AUX sends post-fader, jumper for pre | confirmed | [channel-card](channel-card.md) |
| 24 | Mono AUX handling on the master card | confirmed | [master-card](master-card.md) |
| 25 | Inputs take hot Eurorack levels | confirmed | [system](system.md) |
| 26 | One wide input trim, no pad | confirmed | [channel-card](channel-card.md) |
| 27 | All jacks 6.3 mm (size rule replaced by 118) | confirmed, refined | [system](system.md) |
| 28 | PFL and cue bus in the prototype | confirmed | [system](system.md) |
| 29 | Stereo master meter on the master bus | confirmed | [master-card](master-card.md) |
| 30 | Channel cards independent, added one at a time | confirmed | [system](system.md) |
| 31 | VCA: SSI2162, THD+N target 0.05 % | confirmed | [channel-card](channel-card.md) |
| 32 | Tight budget | confirmed | [system](system.md) |
| 33 | Input receiver: AD8273 at G = 1/2 | confirmed | [channel-card](channel-card.md) |
| 34 | Chainable bus from the start | confirmed | [chain](chain.md) |
| 35 | Linear fader with shaped law | confirmed | [channel-card](channel-card.md) |
| 36 | Fader range +10 dB to off | confirmed | [channel-card](channel-card.md) |
| 37 | Fader scale and markings | confirmed | [channel-card](channel-card.md) |
| 38 | Chain per card, ribbons, no backplane (multi-drop since 175) | confirmed, refined | [chain](chain.md) |
| 39 | Maximum 16 channel cards | confirmed | [chain](chain.md) |
| 40 | Chain power: unregulated ±20 V, local ±15 V | confirmed | [chain](chain.md) |
| 41 | Separate 34-pin audio and 8-pin power ribbons (power 10-pin since 224) | confirmed, refined (224) | [chain](chain.md) |
| 42 | Chain pinouts and grounding (CHAIN.md) | confirmed, refined (210: HF capacitors; 259: decoupling between the grounds) | [chain](chain.md) |
| 43 | 8-segment channel meter (meter form: 119) | confirmed, refined | [channel-card](channel-card.md) |
| 44 | Compressor performance controls | confirmed | [master-card](master-card.md) |
| 45 | Sidechain source selection INT/BUS/EXT | confirmed | [master-card](master-card.md) |
| 46 | Signal levels, performance targets, coupling | confirmed, refined (232: system noise) | [system](system.md) |
| 47 | Tooling | confirmed | [process](process.md) |
| 48 | Fader part: Bourns PTA6043 | confirmed, replaced (252: TT Electronics PS60-1 on the same footprint) | [channel-card](channel-card.md) |
| 49 | Master meter: 12 segments per side | confirmed | [master-card](master-card.md) |
| 50 | Filter simulation outcome: drive jumper, half compensation | confirmed | [channel-card-filter](channel-card-filter.md) |
| 51 | AUX send and return levels | confirmed | [master-card](master-card.md) |
| 52 | Cutoff range 20 Hz to 20 kHz | confirmed | [channel-card-filter](channel-card-filter.md) |
| 53 | Cutoff CV: 1 V/oct, protected | confirmed, refined | [channel-card-filter](channel-card-filter.md) |
| 54 | Latching channel buttons | confirmed | [channel-card](channel-card.md) |
| 55 | Channel strip panel layout (meter form: 119) | confirmed, refined | [panel](panel.md) |
| 56 | Headphone output design | confirmed, refined | [master-card](master-card.md) |
| 57 | Compressor detector: feed-forward log peak | confirmed | [master-card](master-card.md) |
| 58 | Output protection relays | confirmed | [master-card](master-card.md) |
| 59 | Mechanical format: desktop, rail frame (sloped, rear strips: 160) | confirmed, refined (210: pot and fader frames to AGND by jumper, open for metal panels) | [mechanical](mechanical.md) |
| 60 | Prototype power: DC brick, DC-DC, local regulation | confirmed | [power](power.md) |
| 61 | Grounding and chassis | confirmed, refined (210: HF caps, frame bond) | [chain](chain.md) |
| 62 | Separate passive input module (position: 160) | confirmed, refined | [input-module](input-module.md) |
| 63 | Part numbering SX-<category>-<nnn> | confirmed | [process](process.md) |
| 64 | Soft clipping on channels and master | confirmed | [system](system.md) |
| 65 | Switchable fixed low-cut | confirmed | [channel-card](channel-card.md) |
| 66 | Sidechain ducking through channel VCAs | confirmed | [system](system.md) |
| 67 | Cutoff CV jack on the channel card | confirmed | [input-module](input-module.md) |
| 68 | Input header (10-pin KK; 2x6 box header since 181) | confirmed, refined | [input-module](input-module.md) |
| 69 | Stereo buttons switch through DG413 (DC control voltages by the button itself: 152; CD4052B at virtual-earth bus ends: 183) | confirmed, refined | [system](system.md) |
| 70 | Licensing: non-commercial source-available | confirmed, refined (209) | [process](process.md) |
| 71 | Resonance compensation via LM13700 Q VCA | confirmed | [channel-card-filter](channel-card-filter.md) |
| 72 | Level sheet: SSI2162 implementation | confirmed | [channel-card](channel-card.md) |
| 73 | Low-cut at 100 Hz | confirmed | [channel-card](channel-card.md) |
| 74 | Routing sheet: buffers and bus resistors | confirmed, refined (183: CD4052B bus switches) | [channel-card](channel-card.md) |
| 75 | Buttons: GPBS850L with printed caps | confirmed | [panel](panel.md) |
| 76 | Channel meter sheet (LEDs 0805 under a printed bezel: 119) | confirmed, refined | [channel-card](channel-card.md) |
| 77 | Test points: bare SMD pads | confirmed | [process](process.md) |
| 78 | Channel chain and power sheet | confirmed | [channel-card](channel-card.md) |
| 79 | Assembly at JLCPCB, LCSC basic parts (stays JLCPCB after the supplier comparison: 191) | confirmed, refined | [process](process.md) |
| 80 | Power injected in groups of 8 cards | confirmed, refined | [chain](chain.md) |
| 81 | Separate power board | confirmed, refined | [power](power.md) |
| 82 | Log detector: AS3046D | confirmed | [master-card](master-card.md) |
| 83 | Main outputs: THAT1646 (part replaced by 125) | confirmed, refined | [master-card](master-card.md) |
| 84 | Headphone driver: TPA6120A2 | confirmed | [master-card](master-card.md) |
| 85 | Relays: Omron G6K-2F-Y | confirmed | [master-card](master-card.md) |
| 86 | No ready-made bar graphs; meters were 3 mm round LEDs (now 0805 under printed bezels: channel 119, master 162) | confirmed, refined | [panel](panel.md) |
| 87 | Master card power sheet | confirmed, refined (210: HF capacitors; 259: decoupling between the grounds) | [master-card-sheets](master-card-sheets.md) |
| 88 | AUX return implementation | confirmed | [master-card-sheets](master-card-sheets.md) |
| 89 | Compressor implementation | confirmed | [master-card-sheets](master-card-sheets.md) |
| 90 | Sidechain and ducking sheet | confirmed | [master-card-sheets](master-card-sheets.md) |
| 91 | AUX sends implementation | confirmed | [master-card-sheets](master-card-sheets.md) |
| 92 | Master out implementation | confirmed | [master-card-sheets](master-card-sheets.md) |
| 93 | Master meter implementation | confirmed | [master-card-sheets](master-card-sheets.md) |
| 94 | Headphones implementation | confirmed | [master-card-sheets](master-card-sheets.md) |
| 95 | Master card power recheck | confirmed | [master-card-sheets](master-card-sheets.md) |
| 96 | Power sizing rule: own parts worst case, shared parts typical × 1.5 plus use loads | confirmed | [chain](chain.md) |
| 97 | SC_ENV negative, −1 V = 10 dB, summed into the control summer's virtual earth | confirmed, refined (153) | [chain](chain.md) |
| 98 | PFL_ACT drivers and button pull-downs return to PGND | confirmed | [chain](chain.md) |
| 99 | Input-module cable: 1:1 cable (IDC flat cable since 181; length: 160) | confirmed, refined | [input-module](input-module.md) |
| 100 | Power board: 24 V Class II brick, non-isolated TPS54560 buck and inverter at 400 kHz, protection and output fusing, start-up ramp | confirmed | [power](power.md) |
| 101 | Floating supply: the power ribbons' source floats from mains earth (invariant 8); mains supply to the backlog | confirmed | [chain](chain.md) |
| 102 | Channel fader buffer and control summer on an OPA2171 (input range includes V−) | confirmed | [channel-card](channel-card.md) |
| 103 | Master fader-law buffers and summers (U206, U306, U705) on an OPA2171 | confirmed | [master-card-sheets](master-card-sheets.md) |
| 104 | SC_ENV drive: negative DEPTH, follower fed back after 100 Ω, BAT54 clamp | confirmed | [master-card-sheets](master-card-sheets.md) |
| 105 | Input header signals (pin numbers since 181) | confirmed, refined | [input-module](input-module.md) |
| 106 | Strip envelope (35 mm pitch, card ≤ 33 mm, control area ≤ 320 mm), CV jack above CUTOFF, `MECHANICAL.md` contract | confirmed, refined (242: 40 mm pitch) | [mechanical](mechanical.md) |
| 107 | Panel stack: PCB 10 mm below the panel, pots hold the panel, fader screwed to the panel before soldering, top-side parts ≤ 9 mm (underside: 112, 121) | confirmed, refined | [panel](panel.md) |
| 108 | Card fixing: panel on both 2020 rails, two M3 screws per end into T-nuts (now one per end, 120); PCB between the rails, ≤ 318 mm | confirmed, refined | [panel](panel.md) |
| 109 | Chain headers: master at the right end, IN on the left edge, OUT on the right edge (underside), U-loop jumpers, mock-up before the first PCB (underside rules: 121); multi-drop since 175 (positions: 203) | confirmed, refined | [mechanical](mechanical.md) |
| 110 | Channel regulators U501/U502 in D²PAK (onsemi LM317D2TR4G, LM337D2TR4G), tab on about 20 × 20 mm copper stitched to an inner pour (204) | confirmed, refined (204, 238: stackup) | [channel-card-parts](channel-card-parts.md) |
| 111 | Channel electrolytics to SMD at most 5.4 mm tall: ROQANG 47 µF and 10 µF 35 V (LCSC), Panasonic EEE-1VA100NP bipolar (coupling refined by 161) | confirmed | [channel-card-parts](channel-card-parts.md) |
| 112 | Trimmers RV101, RV151, RV182 (3296W, screws down) and jumper headers JP101, JP102, JP151, JP152, J301, J302 on the underside, set through a detachable bottom cover | confirmed (cover: 121) | [channel-card-parts](channel-card-parts.md) |
| 113 | Low-cut capacitors C9-C12: C0G 47 nF 5 % 1206 (Murata, LCSC C21812) instead of film | confirmed | [channel-card-parts](channel-card-parts.md) |
| 114 | Panel pots: Alpha 9 mm with 6 mm T18 knurled shaft, 15 mm, push-on knobs | confirmed | [channel-card-parts](channel-card-parts.md) |
| 115 | Trim stage scaled to a 100 k audio dual pot (same gain law); channel pots TRIM, CUTOFF, RESONANCE, AUX chosen (Thonk, Tayda) | confirmed; all four pots RoHS-cleared by Alpha's declaration (124) | [channel-card-parts](channel-card-parts.md) |
| 116 | RoHS (2011/65/EU + 2015/863) strict for every component and board; compliance source recorded in `parts.csv`; lead-free finish, assembly and hand soldering (invariant 9, passives, audit: 122) | confirmed, refined | [process](process.md) |
| 117 | Button LED colours (JLCPCB basic 0805: MUTE red, PFL yellow, SC SEND/DUCK/COMP BUS green, LOW-CUT/BYPASS white); chain headers Würth 61203421621 and 61200821621 | confirmed | [channel-card-parts](channel-card-parts.md) |
| 118 | Jack size by function: 6.3 mm default for audio to other gear, 3.5 mm for Eurorack-level CV/gate and where 6.3 mm does not fit; cutoff CV jack = 3.5 mm Thonkiconn | confirmed | [system-rules](system-rules.md) |
| 119 | Channel meter: 0805 LEDs under a printed bezel flush in one panel slot, 6.0 mm pitch, column top level with the fader top, scales independent | confirmed, refined (233: column centred on the fader's travel) | [panel](panel.md) |
| 120 | Panel fixing: one centred M3 button-head screw per end plus a printed locating key in the rail slot; second screw returns if the prototype twists | confirmed | [panel](panel.md) |
| 121 | Underside: chain headers, hand-set parts (trimmers, jumpers) ≤ 10.5 mm elsewhere, 10 mm edge keep-out (replaced by 175's header band), detachable bottom cover with feet on cheeks or rails (rear fixing: 160; SMD underneath and the 3 mm gap rule: 201) | confirmed, refined | [mechanical](mechanical.md) |
| 122 | RoHS invariant 9; standard passives get their RoHS source at BOM time; parts.csv audit before the first PCB order | confirmed | [system-rules](system-rules.md) |
| 123 | Channel op amp power levers: U107 NE5532 → TL072, meter U401/U404 TL072 → TL062 | confirmed | [channel-card](channel-card.md) |
| 124 | A maker's general RoHS declaration covers its standard parts: Taiwan Alpha's RoHS II declaration clears every standard Alpha pot (channel CUTOFF, TRIM, AUX, RESONANCE; master Alpha pots once chosen); declarations kept in git-ignored `docs/rohs/` | confirmed | [process](process.md) |
| 125 | Main output driver DRV135UA replaces the end-of-life THAT1646 (same SO-8 pinout) | confirmed (delegated) | [master-card](master-card.md) |
| 126 | Master op amp power levers: U409, U410, U802, U804 TL072 → TL062 | confirmed (delegated) | [master-card-sheets](master-card-sheets.md) |
| 127 | Master electrolytics to SMD (item 111 parts); TO-220 regulators still too tall | confirmed (delegated) | [master-card-sheets](master-card-sheets.md) |
| 128 | Relay drop-out watches both raw rails (U707C on −20V_RAW) | confirmed (delegated) | [master-card-sheets](master-card-sheets.md) |
| 129 | RESONANCE pot RV183 within Alpha's 0.02 W non-B rating: R184 10 k → 12 k (about 17 mW); maximum Q current about 281 µA with R120/R170 36k (140), final by 218 | confirmed | [channel-card](channel-card.md) |
| 130 | Tempco leg R108/R158: end-of-life ERA-V33J102V replaced by Vishay TFPT0603L8200FV 820 Ω plus 180 Ω in series (1 k, about +3370 ppm/K); new R122/R172 | confirmed | [channel-card-filter](channel-card-filter.md) |
| 131 | RELEASE pot RV402 within Alpha's 0.02 W non-B rating: C10K → C100K (RD901F-40-15K-C100K) with R425 620 Ω → 6.2 kΩ, same release law, about 2 mW | confirmed | [master-card-sheets](master-card-sheets.md) |
| 132 | 6.3 mm jacks: Rean NYS216 replaces the Neutrik NMJ6HCD2 on every board (cost); new footprint, pin roles to check on the first part | confirmed (delegated), replaced (248: HOOYA PJ-612G) | [system-rules](system-rules.md) |
| 133 | Through-hole parts hand-soldered by the user; JLCPCB places SMD only (master's expensive ICs hand-soldered on the prototype: 150; prototype only: 190) (tier per board: 202) | confirmed, refined | [process](process.md) |
| 134 | Component values from E24 (capacitors preferably E12/E6); each board owns its value selection and lists justified exceptions in its STATUS.md | confirmed | [process](process.md) |
| 135 | Cost principle: a live performance device, not studio equipment (what may be relaxed for cost, what must stay; the filter stays) | confirmed | [system-rules](system-rules.md) |
| 136 | Cost control: `/cost` and the cost-controller sub-agent, `tools/costs.py` estimate, private ledger of realized costs | confirmed | [process](process.md) |
| 137 | Prefer JLCPCB fee-free parts: basic, then preferred, then extended, then consigned; exceptions with reasons in the board STATUS.md (tier per board: 202) | confirmed, refined | [process](process.md) |
| 138 | SC LPF pot RV501: standard Alpha dual B100K (Thonk) instead of the unsourced C100K dual; same circuit, middle of the sweep 85 Hz | confirmed | [master-card-sheets](master-card-sheets.md) |
| 139 | Channel PFL/SC switch U303 a DG413 (SC send on the NC section, driven from the button's released throw); DG412 no longer used | confirmed (delegated; reviewed by the user 2026-10-17), refined (183: CD4052B) | [channel-card](channel-card.md) |
| 140 | Channel card values on E24 with fee-free parts: E24 pairs for the V/oct feedback and the fader law, meter ladder and filter scaling re-fitted (R111/R161 8k2 by 219); R217 30k1 kept (chain line) | confirmed (delegated; reviewed by the user 2026-10-17) | [channel-card](channel-card.md) |
| 141 | Filter temperature compensation to the backlog: R108/R158 plain 820 Ω with the 180 Ω (FREQ leg still 1 k); TFPT no longer used | confirmed (delegated; reviewed by the user 2026-10-17) | [channel-card-filter](channel-card-filter.md) |
| 142 | MUTE and DUCK switched by the buttons' spare pole into the control summer (10 ms ramp kept); channel U206 DG413 removed (system rule: 152) | confirmed (delegated; reviewed by the user 2026-10-17) | [channel-card](channel-card.md) |
| 143 | Channel input receiver: TL072 difference amplifier G = ½ with 10k 0.1 % resistors instead of the AD8273 (CMRR ≥ 51.5 dB) | confirmed (delegated; reviewed by the user 2026-10-17) | [channel-card](channel-card.md) |
| 144 | Master fader laws (AUX returns, master level) on the channel's E24 values and pairs; 30k1 kept | confirmed | [master-card-sheets](master-card-sheets.md) |
| 145 | Full-size brick: Mean Well GSM220B24-R7B (221 W, Class II, same R7B plug) instead of the GSM160B24-R7B; prototype keeps the GSM120B24-R7B | confirmed | [power](power.md) |
| 146 | Master meter ladder (16k … 120, about 0.45 mA) and R732 22k + 560R on fee-free E24 values; thresholds within 0.14 dB | confirmed | [master-card-sheets](master-card-sheets.md) |
| 147 | Compressor (R420 510k + 51k, R426 120k + 20k, GR ladder 470k/4k3) and SC LPF C503 2 × 47n (Q 0.707; X7R: 237) on fee-free parts; master TL072 symbols ST TL072CDT | confirmed | [master-card-sheets](master-card-sheets.md) |
| 148 | AUX return receivers: TL072 difference amplifier G = ½ with 10k 0.1 % resistors instead of the AD8273 (as 143); AD8273 no longer used | confirmed | [master-card-sheets](master-card-sheets.md) |
| 149 | Compressor R421 a plain 1k on the prototype (end-of-life tempco part dropped); detector temperature compensation to the backlog | confirmed | [master-card-sheets](master-card-sheets.md) |
| 150 | Master DG413, SSI2162, DRV135UA and AS3046D hand-soldered on the prototype (Assembly field, refines 133); production machine-placed (190) | confirmed, refined | [master-card](master-card.md) |
| 151 | Models per role (design sessions Opus; architect, cost controller, validator Sonnet, `/validate … deep` and `/cost … deep` Opus; helpers part-facts Sonnet, build-check, sim-run, stock-check Haiku) and a lighter `/board` start-up (decision files by phase, `STATUS.md` split into `CHECKLISTS.md`, architect review only on contract changes) | confirmed | [process](process.md) |
| 152 | Buttons may switch DC control voltages directly (sequence-independent wiring, smoothing ramp); audio still never through a button; refines 69, confirms 142 and the scope wording | confirmed | [system](system.md) |
| 153 | SC_ENV load 30 kΩ (E24, basic) instead of 30k1 on channel R217 and master R232/R332; ducking 0.03 dB per volt deeper; refines 97 | confirmed | [chain](chain.md) |
| 154 | Decision log in two tiers: short current rulings in the area files, full text in `record/` (`tools/check_decisions.py`) | confirmed | [process](process.md) |
| 155 | Channel SSI2144 ×2 and SSI2162 hand-soldered by the user on the prototype (cost lever 11); bipolar caps replaced by 161; production machine-placed (190) | confirmed, refined | [channel-card](channel-card.md) |
| 156 | Power board dividers on fee-free E24 values: UVLO 680k / 39k (start 21.3 V, stop 19.0 V), RT 240k, buck compensation 16k; refines 100 | confirmed | [power](power.md) |
| 157 | Power switch: snap-in rear-panel rocker (Legion SS11-BBIWG-R20-R) wired to a JST XH header J102 instead of a board-mounted switch; refines 100 | confirmed, refined | [power](power.md) |
| 158 | Power board C103 Nichicon UHE 100 µF 50 V radial (hand-soldered; SMD since 236); sync capacitors 10 pF C0G 50 V 0603 basic instead of 100 V 0805; refines 100 | confirmed, refined | [power](power.md) |
| 159 | Power board buck catch diode D201 SS54 in SMA (C22452, basic) on a D_SMA footprint, fixing the SMC footprint mismatch; refines 100 | confirmed | [power](power.md) |
| 160 | Rear and frame: input module on edge with NYS216 jacks stacked L above R, one FR4 rear strip per channel between the rear rail and a bottom angle, sloped frame (wedge cheeks), input cable 100 mm provisional; refines 59, 62, 99, 108, 121 | confirmed, refined (240: third rail instead of the angle; 242: 104 mm, row boards, jacks two by two); 248: vertical jack, upright board **[proposed]** | [mechanical](mechanical.md) |
| 161 | Channel audio coupling: each 10 µF bipolar becomes two ROQANG 10 µF (SX-C-024) back to back, placed by JLCPCB, no new fee type; X5R option dropped, test 11 checks the pair; master to follow; refines 111; values of the pairs into 10k or less: 249 | confirmed | [channel-card-parts](channel-card-parts.md) |
| 162 | Master section 4 strips with rear jacks on two row boards, power bay (on-edge power board, two module sizes planned), chain 1 next to the master, single front rail, headphones panel-mounted on the master top panel, master heatsinks under the card, master meter 0805 under bezels; refines 56, 80, 86, 109, 121, 157, 160 | confirmed, refined (242: three rear rows; 243: XLR, booth, row boards re-divided); 248: vertical jack, upright board **[proposed]** | [mechanical](mechanical.md) |
| 163 | Rear row-board ribbons: two 26-pin shrouded IDC headers, J603 (outputs, AUX sends sheet) and J903 (inputs and ground lift, Power sheet), pairs with a ground between them; row boards carry only jacks, header and SW901; refines 87, 88, 90-92, 162 | confirmed, refined (244: mains off J603; 245: booth on J603 pins 2, 3, 5, 6); 248: vertical jack, upright board **[proposed]** | [master-card-sheets](master-card-sheets.md) |
| 164 | A lab's RoHS test report on package families, via the maker or reseller, is a RoHS source; clears SSI2144SS-TU and SSI2162SS-TU (SGS report via Electrokit; coverage of both confirmed by Sound Semiconductor 2026-10-13); refines 124 | confirmed | [process](process.md) |
| 165 | Cutoff CV chaining: CV OUT jack (total cutoff control, 1 V/oct, from FCV through U107B), jumper JP181 CV ONLY / CV + POT through the CV IN jack's normal contact, BZT52C11 pair clamping the cutoff summer (SSI2144 pin within about ±128 mV); panel row for /system; refines 20, 53; jumper replaced by the +KNOB button and the resistor values swapped by 197, 198; V/OCT trim and CV OUT gain by 230 | confirmed | [channel-card-filter](channel-card-filter.md) |
| 166 | Cutoff CV IN and CV OUT jacks side by side in panel row 3 (IN left, 16 mm between centres); a CV patch cable between cards joining their AGNDs is allowed; refines 55, 106 | confirmed | [panel](panel.md) |
| 167 | Heat: passive, perforated bottom cover intake, four 2 × 30 mm slots per channel rear strip, no cheek or top openings; design point 22 K above room (57 °C on a 35 °C stage, up to 8 cards); master heatsinks to about 6.5 °C/W under 95; `tools/heat_budget.py` [estimate] until the prototype is measured, full-size cooling after; refines 121, 160, 162 | confirmed, refined (242: nine 2 × 15 mm slots; 250: 46 holes in the bay's rear strip, 24 K at 8 cards) | [mechanical](mechanical.md) |
| 168 | Power LED on the power bay's top strip: 3 mm WP710A10LGD in a Bivar CR-104 clip, wired to JST XH J103 (R104 stays on the board); D103 0805 off the board; refines 60, 100 | confirmed | [power](power.md) |
| 169 | Headphone jack: panel Rean NYS230, card header J751 Molex KK 254 1x3 (1 T, 2 R, 3 S), ready-made lead Molex 217797-1031; refines 56, 162 | confirmed | [master-card](master-card.md) |
| 170 | Master LEDs all 0805 basic parts: meter as the channel, gain-reduction LEDs yellow, PFL-active LED D752 0805; no 3 mm LED on the master; refines 86, 162 | confirmed | [master-card](master-card.md) |
| 171 | Cost estimate counts every off-board part (`docs/costs/offboard.csv`) and the two rear row-board PCBs; refines 136 | confirmed | [process](process.md) |
| 172 | Master bipolar 10 µF ×16 → back-to-back ROQANG 10 µF pairs (as 161), DRV135 sense capacitors included at 5 µF; nothing consigned; refines 127 | confirmed (delegated) | [master-card-sheets](master-card-sheets.md) |
| 173 | Master NE5532 → TL072 in ten packages (AUX returns, compressor, SC bus); audible bus summers, send drivers and master out I-V stay NE5532 | confirmed | [master-card-sheets](master-card-sheets.md) |
| 174 | Master regulator heatsinks Wakefield 637-10ABPE; junction limit the parts' 125 °C rating instead of 100 °C (refines 95 and 167's junction target); enclosure depth to `/system` | confirmed | [master-card-sheets](master-card-sheets.md) |
| 175 | Multi-drop chain cables in 8-card sections: one audio and one power header per card (pin 1 to the front), standard audio section of 8 card sockets plus two end sockets joined by a coupler board, one power section per group of 8; replaces the U-loop jumpers and the mock-up; refines 38, 80, 109, 121, 162 (positions: 203) | confirmed, refined (242: 42 mm of cable per 40 mm strip) | [chain](chain.md) |
| 176 | Master regulator zone at least about 190 mm behind the front rail's inner face, where the sloped floor clears the 25.4 mm Wakefield heatsinks plus 3 mm (with 240's 84 mm rear from about d 105-110; zone kept until the master layout); no frame change; refines 162, 174 | confirmed (delegated) | [mechanical](mechanical.md) |
| 177 | AUX return MUTE and DUCK switched by the buttons' spare poles as channel 142 (rule 152); U208/U308 DG413 removed, master DG413 ×10 → ×8; refines 88, 150 | confirmed | [master-card-sheets](master-card-sheets.md) |
| 178 | Chain flat cable Würth WR-CAB 28 AWG with a maker-stated 1 A (34-way and true 8-way, 1 m cut lengths; power 10-way since 224) instead of the unrated 3M 3365; keeps 96's rule; refines 175 | confirmed | [chain](chain.md) |
| 179 | Input cable ready-made Molex 217796-1101 (150 mm, 22 AWG) instead of hand crimping; 1:1 wiring checked on the sales drawing or with a meter on delivery; crimp parts the fallback; refines 99, 160 | confirmed | [input-module](input-module.md) |
| 180 | Input cable a self-made IDC flat cable on shrouded box headers instead of the Molex lead (about €4 per channel); NYS216 jacks kept; refines 68, 99, 179; details in 181 | confirmed; jacks HOOYA PJ-612G since 248 | [input-module](input-module.md) |
| 181 | Input header Adam Tech BHR-12-VUA 2x6, no latches; cable Würth WR-CAB 12-way with FCS-12-SG sockets, 150 mm, 1:1; misplug-safe pinout 1 DO_L, 2 AGND, 3 L+, 4 L−, 5-8 AGND, 9 R+, 10 R−, 11 AGND, 12 DO_R; refines 68, 99, 105, 179, 180 | confirmed, refined (246: third socket, longer; 261: misplug tolerance on the channel card's J1 only) | [input-module](input-module.md) |
| 182 | Brick jack Kycon KPJX-PM-4S panel mount on the bay's rear strip, wired pin n to pin n by four 18 AWG wires to a JST VH 4-pin header J101, instead of the PCB jack KPJX-4S; refines 100 | confirmed | [power](power.md) |
| 183 | Channel bus assign, PFL and SC send on three CD4052B (JLCPCB preferred) at the virtual-earth bus ends instead of two DG413; released throws to AGND; VDD +5 V, VEE about −6.2 V from a zener on the chain sheet; low-cut and bypass stay DG413; refines 69, 74, 139 | confirmed (the user chose the lever 2026-10-19; circuit details for review) | [channel-card](channel-card.md) |
| 184 | Channel trimmers BOCHEN 3296W-1-503 from LCSC (SX-TRIM-002) instead of Bourns from Mouser; same outline and footprint, ±250 ppm/K | confirmed (the user chose the lever 2026-10-19) | [channel-card-filter](channel-card-filter.md) |
| 185 | Power board is the small module (up to 8 cards): two power headers, master and chain 1 (J401, J402, F401-F404); chain 2 header J403 and fuses F405/F406 removed; board 177 mm; full-size module after the prototype measurement; refines 100, 162 | confirmed | [power](power.md) |
| 186 | Power board PCB: 2 layers 1 oz lead-free HASL; outline 177 × 35 mm referenced to the panel; two M3 bracket holes to the top strip, no rear fixing (MECHANICAL change for /system); ribbon headers flat, pin 1 to the front; built by scripts; refines 100, 162 | confirmed | [power](power.md) |
| 187 | Power board input EMI filter: pi filter after Q102, C108 4.7 µF 100 V, L101 2.2 µH SRP7028A, then C103; no new part type; refines 100 | confirmed | [power](power.md) |
| 188 | Power bay layout: power board back face 6 mm from the cheek, master heatsinks at least 10 mm inside the master card's right edge, inverted-L printed brackets to the top strip's centreline (about 309 and 144 mm), power LED hole about 290 mm, chain cables cross in front of the heatsink zone; refines 162, 168, 174, 176, 186 | confirmed, refined (250: jack and rocker on the bottom row, holes above) | [mechanical](mechanical.md) |
| 189 | Power board switch-node RC snubber footprints across D201 and D301 (R208/C215, R308/C315, 0805), DNP, fitted only if the bench shows ringing; refines 100 | confirmed | [power](power.md) |
| 190 | Hand-soldered SMD chips (150, 155) are prototype-only: the first prototype keeps them; production machine-places every SMD part; prototype consignment of the SSI chips rejected (about €52, logistics, likely MOQ); refines 133, 150, 155 | confirmed | [process](process.md) |
| 191 | PCBA supplier stays JLCPCB; AISLER and PCBWay rejected on cost (per-part fees on 230 SMD types); pre-reflow fee avoided by SMD-only order files; refines 79 (tier per board: 202) | confirmed, refined | [process](process.md) |
| 192 | Filter stays on every channel; SPARE2-5 reserved as two stereo filter buses FLT1/FLT2 on U302's free throws, B on a solder jumper (default AGND); master 100 Ω terminations; refines 175, 183 | confirmed | [chain](chain.md) |
| 193 | Channel 78L05 fed through two 150 Ω 0805 in series (R506/R507): about 95 °C instead of 146 °C worst case at 57 °C air; refines 78 | confirmed | [channel-card](channel-card.md) |
| 194 | Channel card PCB: one board with SMD parts on both sides, JLCPCB Standard PCBA (one-sided leaves 33 to 38 of 395 parts, in 0805 and 0603); about €130 more per order [estimate]; two-board stack rejected; underside rule 121, J1 underneath and the Economic PCBA rule to follow in /system; regulators underneath [proposed] | confirmed (the user 2026-11-24); regulator position and contract texts **[proposed]** | [channel-card](channel-card.md) |
| 195 | Channel strip panel arrangement: fader 9 mm right, 25 mm tape strip, controls to the rear, PFL beside MUTE, AUX pots staggered, RESONANCE beside BYPASS, section lines, legends below, pot scales, 8 mm button caps; refines 55, 106, 119 | confirmed (the user 2026-11-24), refined (205: distances confirmed; 222: RESONANCE and the filter buttons swap sides; 228: PFL behind MUTE, BALANCE above the fader); legends **[proposed]** | [panel](panel.md) |
| 196 | Master level on a 60 mm fader instead of the rotary pot; refines 92 | confirmed (the user 2026-11-24); drawn 2026-11-24; refined (252, 255: fader part) | [master-card](master-card.md) |
| 197 | Cutoff CV attenuator CV AMT (B100K into R182, R181 100k / R188 200k), +KNOB panel button in place of JP181, panel option C (TRIM beside LOW CUT, CV AMT and +KNOB row under the CV jacks, smaller TRIM / RESONANCE / CUTOFF knobs); J1 placed by the layout; refines 53, 55, 165, 166, 195 | confirmed (the user, /system 2026-11-24), refined (205: distances and J1); knob sizes **[proposed]** | [channel-card-filter](channel-card-filter.md) |
| 198 | A button pole may change a DC control path over between two resistive paths (no rail or chain line on either throw, wetting-level current); no ramp where the input already accepts steps (cutoff CV); refines 152 | confirmed (the user, /system 2026-11-24) | [system](system.md) |
| 199 | Sidechain: THRESHOLD B10K 0.26-1.8 V, LPF button inverted (lit = filter in), ducking LED following SC_ENV; refines 44, 45, 46, 90 | confirmed (the user 2026-11-24); legends and LED position **[proposed]** | [master-card-sheets](master-card-sheets.md) |
| 200 | Filter self-oscillation: resonance limit jumper JP182 (fitted by default, 30k in parallel with R120/R170), L/R link R194 10k; refines 17 | confirmed (the user 2026-11-25); R120/R170 final by 218, R123/R173 provisional (oscillation level) | [channel-card-filter](channel-card-filter.md) |
| 201 | Underside by the gap to the cover: every underside part 3 mm above the bottom cover (gap about 10.8 mm + 0.24 × d with 242, estimate); SMD parts up to 5.5 mm underneath on two-sided boards (channel card), in the header band at least 2 mm from the shrouds; J1 underneath near the rear; channel regulators under the fader [proposed]; refines 121, 162, 175 | confirmed (the user 2026-11-30), refined (205: J1 position) | [mechanical](mechanical.md) |
| 202 | JLCPCB assembly tier per board: channel card Standard PCBA two-sided, master and power Economic one-sided; part choice by tier (fewer types on the channel card), two-sided position file; cost model about €110 more per order (€914 at 4 channels); refines 133, 137, 191 | confirmed (the user 2026-11-30) | [process](process.md) |
| 203 | Chain header positions by principle: behind the fader zone along one card edge clear of control pins, same on every card; master audio header at the channel card's audio header position (socket at the standard 37 mm spacing); values after the panel arrangement is final; refines 109, 162, 175 | confirmed (the user 2026-11-30), values by 205; master socket 37.6 mm from the last channel's since 242 | [mechanical](mechanical.md) |
| 204 | Channel card PCB stackup, layers and finish superseded by 238 (6 layers, ENIG): 4 layers, 1 oz outer / 0.5 oz inner, lead-free HASL; L2 AGND plane, L3 power pours and PGND; regulator tabs stitched to L3, worst case about 102 / 95 °C at 57 °C air [estimate]; refines 110, 194 | confirmed (the user 2026-12-02), refined (238: 6 layers, ENIG); heat **[estimate]** | [channel-card](channel-card.md) |
| 205 | Channel strip values: panel positions, section lines, chain headers J503 u 5.0 / d 140.6 and J501 u 28.0 / d 180, header band d 116-221, J1 along the card (position: 214); input cable reach [estimate]; refines 195, 197, 201, 203 | confirmed (the user 2026-12-02), refined (214: J1 position; 222: HPF row; 228: LEVEL section; 233: meter); legends and regulator position **[proposed]** | [panel](panel.md) |
| 206 | Panel marking, underside only: every panel design carries a revision block `<PANEL> r<n> <YYYY-MM>` and JLCPCB's `JLCJLCJLCJLC` order-number marker on its underside legend, in the 20 mm under the rear rail, clear of the centreline screw and key; nothing on the top faces | confirmed (the user 2026-12-04) | [panel](panel.md) |
| 207 | Panel art B2 (white stage bars with knocked-out names and flow arrows, ladder and knee glyphs, scale arcs, RESONANCE 0/5/10, condensed legends; legend print only) and the SYNTSAMIX logo with speed trails (smallest 70 mm; footprints 120 and 70 mm); logo on the power bay's top strip proposed | confirmed (the user 2026-12-04); logo placement [proposed] | [panel](panel.md) |
| 208 | Knobs: Thonk T18 Davies 1900h clone on every pot, Mini MXR on CUTOFF, colour by section (cutoff dark red, sends dark blue, compressor mustard, sidechain forest, rest black); fader caps: 255 | confirmed (the user 2026-12-04), refined (255: printed fader caps) | [panel](panel.md) |
| 209 | Name and logo are trademarks outside the licenses; contributions only under the Contributor Agreement in `CONTRIBUTING.md`; business material kept out of the public repo (CLAUDE.md rule 10); refines 70 | wording [proposed] until an IP lawyer's review | [process](process.md) |
| 210 | ESD protection: IEC 61000-4-2 (±4 kV contact, ±8 kV air, criterion B); clamps at the entry of the board holding the active part (one ≥ 22 V TVS type on inputs, rail diodes on outputs); pot and fader frames to AGND by solder jumper; two 1 nF AGND-PGND per card (2.2 nF by 212); CMOS series resistors (logic inputs only, 212); footprints and an ESD-simulator test at bring-up; invariant 10 | confirmed (the user 2026-12-04), refined (211: channel parts; 212: 2.2 nF stitching) | [system](system.md) |
| 211 | Channel card ESD parts: TVS H24VND3BA (SX-D-019) on J1 and CV IN, the system type; CV OUT rail diodes; AGND-PGND 2.2 nF C0G (SX-C-009) instead of 1 nF; 10k at button-fed CMOS inputs, none on the bus switch terminals; frame jumpers; applies and refines 210 | confirmed (the user 2026-12-04); 2.2 nF made system-wide by 212 | [channel-card](channel-card.md) |
| 212 | AGND-PGND stitching: two 2.2 nF C0G ≥ 50 V (SX-C-009, basic) per card, channel and master, instead of 1 nF; about 1.8 kΩ per card at 20 kHz, star point unchanged; series-resistor rule limited to CMOS logic inputs, chain audio-bus switch terminals exempt; refines 210 | confirmed (the user 2026-12-04), refined (259: decoupling between the grounds) | [system](system.md) |
| 213 | REACH (EC 1907/2006): record and declare, not a veto; `REACH: <source, Candidate List date, SVHC none or substance>` in `parts.csv` for every part and other article, by maker statement (as 124) or lab screening (as 164); an SVHC above 0.1 % of a component is recorded and feeds the Article 33 information and the SCIP notification; collected at BOM freeze, audited with the RoHS audit, refreshed before each production batch; filings in the private repository; invariant 11 | confirmed (the user 2026-12-05) | [system-rules](system-rules.md) |
| 214 | Channel card input header J1 at u 16.5 / d 279.0 (was u 17.6 / d 282): pin field centred between the CV jack courtyards, body in front of the TRIM pot's pin; refines 205 | confirmed (the user 2026-12-05); cable reach **[estimate]** | [mechanical](mechanical.md) |
| 215 | Channel card supply layer (L4 in 238, inner layer 2 before): ±15 V comb (spines on the long edges, 4.2 mm fingers alternating every 4.5 mm), −20 V raw island and +15 V block under the regulators; PGND, +5V and VEE as tracks on the signal layers; refines 204 | confirmed (the user 2026-12-06), refined (238: supply layer L4); dimensions as built by `pcbroute_rules.py` | [channel-card](channel-card.md) |
| 216 | Beat LED on the cue bus: tuning aid in the prototype scope, on the master card (rectified cue sum, 0.2-10 Hz band-pass, comparator, one 0805 LED to PGND, enabled by PFL_ACT); no oscillator, jack or chain change; about €1-2 and 5 mA per rail [estimate] | confirmed (the user 2026-12-09), refined (221: circuit, drawn; legend TUNE); LED position **[proposed]**; bench check at the master breadboard | [system](system.md) |
| 217 | Channel HPF in the prototype scope: 12 dB/oct high-pass beside the ladder, sharing CUTOFF, RESONANCE and CV, with a lit HPF button beside BYPASS; the low-cut stays; replaces 8 | confirmed (the user 2026-12-09), refined (220: resonance target; 222: panel row); budgets in `ARCHITECTURE.md` since 2026-12-10; circuit values **[proposed]** until breadboard test 15 | [system](system.md) |
| 218 | Resonance limit with JP182 open: R120/R170 = 36k final (about 281 µA, k about 2.8 on the reference chip, no oscillation on any chip); R123/R173 30k stay provisional; refines 200 | confirmed (the user 2026-12-09) | [channel-card-filter](channel-card-filter.md) |
| 219 | Filter output scale: R111/R161 = 8k2 (SX-R-105, basic) for the hot drive default; revisited only if tests 4 and 7 move the default to medium drive; refines 140 | confirmed (the user 2026-12-09); drawn 2026-12-10 | [channel-card-filter](channel-card-filter.md) |
| 220 | HPF resonance like the ladder's: self-oscillation from about the ladder's pot position at about its level, none with JP182 open; candidate circuit (33k regeneration, diode limiter from the band-pass output, damping control mixed from QW and QLIM) simulated; refines 217 | target confirmed (the user 2026-12-10); circuit drawn 2026-12-10, circuit and values **[proposed]** | [channel-card-filter](channel-card-filter.md) |
| 221 | Beat LED circuit: one TL072 (U753) on the headphones sheet, half-wave rectifier-summer with averaging feedback, three poles near 3.3 Hz, 0.16 Hz DC block, comparator ±29 mV, two MMBT3904 (LED switch, PFL_ACT enable), green 0805 LED D755; no LM339 section, no new part type; about €1 and 3 / 2 mA per rail typical; refines 216 | confirmed (the user 2026-12-10); drawn 2026-12-10; legend TUNE confirmed; LED colour and position **[proposed]**; bench check at the master breadboard | [master-card-sheets](master-card-sheets.md) |
| 222 | HPF panel row, option B: RESONANCE at u 24.5 / d 211 with its pot turned 180° (pins behind the shaft, clear of the audio header), HPF at u 8.5 / d 205.125 and BYPASS at u 8.5 / d 216.875 in the left column; CUTOFF stays; HPF LED white; refines 195, 205, settles 217's panel row | confirmed (the user 2026-12-10); legends **[proposed]**; button pins against the underside parts checked by the re-placement | [panel](panel.md) |
| 223 | Heat after the channel HPF: 167's 22 K design point and vents kept although the estimate is 23 K (4 cards) and 27 K (8 cards); the prototype measurement decides; keeps 167 | confirmed (the user 2026-12-10); estimate until the prototype is measured | [mechanical](mechanical.md) |
| 224 | Power ribbon 10-way (2×5): three conductors per rail, pins 1-3 V−, 4-7 PGND, 8-10 V+, one Würth header, socket and cable type on every board (0.78 A per conductor at worst case for 8 cards since BALANCE, 0.75 A when decided); the Eurorack size rule of 41 given up for it, warnings in the user documentation and silkscreen instead; refines 41, 80, 96, 175, 178 | confirmed (the user 2026-12-10); boards to redraw; socket temperature rise measured on the first full group of 8 | [chain](chain.md) |
| 225 | CV AMT scale: 0, ½ and 1V/O, ticks per ⅛ V/oct on the pot's loaded law (half depth at 62 % of the turn); refines 207 | confirmed (the user 2026-12-13) | [panel](panel.md) |
| 226 | Master card ESD parts: TVS H24VND3BA on the nine J903 jack lines; 1N4148W pairs to ±15 V on the four AUX send tips and at J751 (rings unclamped, mains keep the DRV135's 1N4007); 10k at every DG413 control net from a button, jack switch or PFL_ACT; C914/C915 2.2 nF AGND-PGND; frame jumpers on 13 pots; applies 210 and 212, refines 87, 91, 94 | confirmed (the user 2026-12-12: output clamps); drawn 2026-12-12 | [master-card-sheets](master-card-sheets.md) |
| 227 | Channel BALANCE control: one single linear pot offsets the SSI2162's two control pins against each other (DC only, no audio in the pot); cut only, the far side fades to off, centre = both sides at fader level; acts with the fader (post-fader AUX and the buses follow, PFL, meter, SC send and pre-fader AUX do not); replaces 22, refines 72 | confirmed (the user 2026-12-19); circuit confirmed the same day (`simulation/level/balance.py`); pot SX-POT-018 (Thonk, B100K centre detent) and the values for it confirmed the same day; drawn 2026-12-19, in the system budgets since the same day | [channel-card](channel-card.md) |
| 228 | BALANCE panel position: BALANCE at u 24.5 / d 107 above the fader; MUTE at u 8.5 / d 99 and PFL at u 8.5 / d 110.75 stacked in the left column; LEVEL section line at d 116.6; refines 195, 205; follows 227 | confirmed (the user 2026-12-19); BALANCE legend's place confirmed by 255; legend wording, scale and the line's exact place **[proposed]**; footprint fit and the PFL LED to check in the re-placement | [panel](panel.md) |
| 229 | Panel pots stay Alpha from Thonk and Tayda for the prototype despite EU import costs; every panel pot has a threaded bushing with a nut; real import costs then decide on re-sourcing from the EU (Alps RK09L114001E first for BALANCE); SX-POT-016 from Thonk; keeps 114 | confirmed (the user 2026-12-19) | [channel-card-parts](channel-card-parts.md) |
| 230 | V/OCT trimmer RV182 moved from the cutoff summer into the ladder branch (10k rheostat, SX-TRIM-003; R110/R160 91k, summer feedback fixed 192k, R191 2k): CV OUT and the HPF no longer follow the trim; refines 165, 140, 184 | confirmed (the user 2026-12-19); simulated and drawn the same day | [channel-card-filter](channel-card-filter.md) |
| 231 | Full-size brick GSM220B24-R7B kept as provisional (about 79 % at sizing, 99 % at worst case with HPF and BALANCE) until the prototype is measured; every new channel feature states its effect on it; keeps 145, refines 96 | confirmed (the user 2026-12-19); load **[estimate]** | [system](system.md) |
| 232 | System noise targets at the main output, 16 channels, SNR at +4 dBu A-weighted: faders down ≥ 90 dB, all open bypassed ≥ 85 dB, all ladders engaged ≥ 78 dB; compressor makeup recorded without a limit; refines 46 | confirmed (the user 2026-12-19); calculated, to verify on the bench | [system](system.md) |
| 233 | Channel meter 9 mm forward (CLIP / −30 at d 78 / 36), centred on the fader's travel, clear of MUTE's legend; every button legend hangs from its own cap, channel and master, not on the pots' baseline; refines 119, 205, 228 | confirmed (the user 2026-12-19); bezel peg holes at d 57 / 39 **[proposed]**; fit checked by the re-placement | [panel](panel.md) |
| 234 | Side cheeks in oak or similar hardwood, CNC-routed by the user; the three rails (240) and cover joined by bonding wires instead of metal cheeks; refines 59, 160, 188 | confirmed (the user 2026-12-19); construction (rail pockets, M5 screws) **[proposed]**; relief and shield: 235 | [mechanical](mechanical.md) |
| 235 | Fire safety of the case (IEC 62368-1): oak at least 6 mm everywhere, 5 mm relief in both cheeks, bare aluminium shield in the right one, cover holes at most 3 mm, round holes in the power bay's rear strip, V-0 filament for brackets and bezels; refines 119, 167, 188, 234 | confirmed as a task (the user 2026-12-20), details chosen by Claude; refined (251: the card-edge rule for 40 mm strips); 4th edition (EN IEC 62368-1:2024) changes checked, Annex S and side openings to read before a sale | [mechanical](mechanical.md) |
| 236 | Power board parts from the pre-ordering check: TPS54560B converters, C103/C212/C312 one SMD 100 µF 50 V (Panasonic EEEFP1H101AP, machine-placed, one fee), ramp capacitors 47 nF X7R; refines 100, 133 (this board), 158 | confirmed (the user 2026-12-20) | [power](power.md) |
| 237 | Sidechain LPF C502, C503, C521: 47 nF X7R 0805 (SX-C-031, JLCPCB basic) instead of C0G, not stocked in 0805; sidechain only, never the main path; refines 90, 147 | confirmed (the user 2026-12-21); drawn 2026-12-21 | [master-card-sheets](master-card-sheets.md) |
| 238 | Channel card PCB: 6 layers, lead-free ENIG, 0.15 mm track and clearance; L2 and L5 AGND planes, L4 the ±15 V comb, three signal layers, with four signal layers as the fallback; $57.60 for 5 boards (quote form); refines 204, 215 | confirmed (the user 2026-12-21); refined (239: routed with three signal layers); heat **[estimate]** | [channel-card](channel-card.md) |
| 239 | Channel card routed with Freerouting inside the project's scripts around locked comb, regulator copper and critical nets; result kept as data; three signal layers closed, no vias in SMD pads; refines 215, 238 | confirmed (the user 2026-12-21); regulator heat **[estimate]** | [channel-card](channel-card.md) |
| 240 | Rear frame: third 2020 rail at the bottom rear instead of the angle, 84 mm inside at the rear (slope about 10.3°, 41.7 mm between the rear rails), rear strips at 90° to the top panels on both rear rails; refines 160, 162, 234 | confirmed (the user 2026-12-21), refined (242: 104 mm, 13.6°); cover's rear fixing at the tilt **[proposed]** | [mechanical](mechanical.md) |
| 241 | Balanced direct outputs in the prototype scope: stereo, pre-fader, post-filter, two 6.3 mm jacks per channel on the input module (four jacks per module); insert points left out (backlog); refines 68, 181 | confirmed (the user 2026-12-27); circuit confirmed 2026-12-28: impedance-balanced like the AUX sends, 100 Ω, no DC-blocking capacitor; channel card drawn, input module to draw; frame: 242 | [system](system.md) |
| 242 | Frame for the direct outputs: strip pitch 40 mm (39.8 mm strips, card still 33 mm), rear 104 mm inside (slope about 13.6°, three rows: vents, IN L/R, OUT L/R side by side), master 140 mm and bay 35 mm kept, unit 40 mm × channels + 175 mm; refines 106, 160, 162, 167, 175, 240, 241 | confirmed (the user 2026-12-27); 40 against 41-42 mm after measuring an NYS216; 120 mm master dropped and booth output decided by 243; jack now by 248, upright boards **[proposed]** | [mechanical](mechanical.md) |
| 243 | Main outputs on two male XLR panel connectors in place of their TRS pair (DRV135 drivers kept); booth output on a 6.3 mm TRS pair; master stays 140 mm; XLR part by 244; refines 118, 125, 162, 163, 242 | confirmed (the user 2026-12-27); refined (244: XLR part and wiring; 245: booth output); rear layout and legends **[proposed]** | [master-card](master-card.md) |
| 244 | Main output XLRs: Neutrik NC3MAV on a small XLR board behind the rear piece, wired by two KK leads to J701/J702 on the master card; 1 AGND, 2 hot, 3 cold, G contact to pin 1; mains off ribbon J603; refines 163, 243 | confirmed (the user 2026-12-28); lead length at layout | [master-card](master-card.md) |
| 245 | Booth output: stereo, tapped before the MASTER fader (MAIN_L/R_SUM), own BOOTH knob, driver as the AUX sends (impedance-balanced), mute relay on RLY_N; refines 58, 85, 243 | confirmed (the user 2026-12-28); drawn 2026-12-28, ribbon pins (J603 2/3, 5/6) and knob position confirmed | [master-card](master-card.md) |
| 246 | Input module's output board: own KiCad project in the input module's folder (J4 OUT L, J5 OUT R, R1/R2, J6); third FCS-12-SG socket on the input cable (channel card, input board mid-cable, output board), no new part type; refines 62, 99, 181, 241, 242 | confirmed (the user 2026-12-28, ring resistors SX-R-124 included); cable length [estimate] until the layout; `INPUT-MODULE.md` cable table done 2026-12-31; 261: empty input grounded; 248: vertical jack, upright board **[proposed]** | [input-module](input-module.md) |
| 247 | Two tracks in the channel card's L5 ground plane: L_PRE and R_PRE (direct output feeds) run about 130 mm each inside the L5 AGND plane, the plane in one piece, L2 whole; the six parts added with every old track kept; refines 238, 239 | confirmed (the user 2026-12-28); coupling figure **[estimate]** | [channel-card](channel-card.md) |
| 248 | 6.3 mm rear jacks: HOOYA PJ-612G (SX-CONN-034, LCSC C48982471), vertical, metal 3/8"-32 bushing, board upright about 24.2 mm behind the rear panel (fits the NC3MAV's 24.0 mm); replaces the NYS216; refines 132, 162, 163, 242, 246 | confirmed (the user 2026-12-28); footprint and pin roles on a sample; one upright board per input module and one for the master's rear **[proposed]** | [system-rules](system-rules.md) |
| 249 | Channel response with the filter bypassed brought inside ±0.5 dB, 20 Hz to 20 kHz, by values only: coupling pairs into 10k or less are two 47 µF 35 V (SX-C-032, same 5 × 5.4 mm can), trim feedback C7/C8 10 pF (SX-C-033); no copper change; refines 115, 161 | confirmed (the user 2026-12-29: the fix by values, then the values 47 µF and 10 pF) | [channel-card-parts](channel-card-parts.md) |
| 250 | Power bay rear strip: brick jack and rocker side by side on the bottom jack row, 46 round holes of 3 mm (about 3.2 cm²) in the band above them, top in line with the channel slots; estimate 22 / 24 / 26 K for 4 / 8 / 16 cards; refines 167, 188, 235 | confirmed (the user 2026-12-29); press on a real strip at delivery | [mechanical](mechanical.md) |
| 251 | Raw-rail parts at a channel card's side edges, restated for the 40 mm strip: top-side parts and copper on the raw ±20 V up to 3 mm tall anywhere, taller ones at least 2 mm inside each side edge (at least 5.5 mm to the wood); replaces 235's 4 mm figure; refines 235, follows 242 | confirmed (the user 2026-12-29); lip depth and position to check at the cheek drawing | [mechanical](mechanical.md) |
| 252 | Fader: TT Electronics PS60-1 (−10 to +70 °C, 100,000 cycles) in place of the Bourns PTA6043 (−10 to +50 °C, under the 57 °C design air), drop-in on the same footprint, channels and master; GPBS850L buttons stay (8 K inside); refines 48, 107, 167, 196 | confirmed (the user 2026-12-29), refined (253, 255: prototype part, cap, slot); order code (lever), footprint check, cap fit and `parts.csv` row in the board session | [system-rules](system-rules.md) |
| 253 | Channel fader on the prototype: Same Sky PTNS2-6015M-B10 (SX-POT-019; 15 mm metal lever, −10 to +75 °C, same hole pattern, no copper change), marked for a later substitute because of its 10,000-cycle life (TT PS60-1 of 252 with a 15 or 17.3 mm lever); no 10 mm lever; refines 48, 252 | confirmed (the user 2026-12-29), refined (255: RV701 too, slot, screws, cap) | [channel-card-parts](channel-card-parts.md) |
| 254 | Ground-lift switch SW901: the GPBS850L button (SX-SW-001), both poles in parallel, out = bonded, in = LIFT, no LED, on the upright rear board with a tall captive printed cap (17.1 mm, 8.4 mm square hole); SX-SW-002 unused; refines 61, 87, 162, 163, 248 | confirmed (the user 2026-12-29); cap length from a measured PJ-612G, print on a real switch; upright board **[proposed]** by 248; legend wording **[proposed]** | [master-card](master-card.md) |
| 255 | Fader caps printed in PETG (grey channels, white master) in place of the Sifam Sleek; RV701 the Same Sky PTNS2-6015M-B10 on the prototype; panel slot 3.0 × 66 mm; countersunk M2 fader screws; refines 107, 196, 208, 228, 235, 252, 253 | confirmed (the user 2026-12-30); travel, slot clearance and cap fit on a delivered fader, countersink on a test piece; RV701 fields in a master session | [panel](panel.md) |
| 256 | OFFSET trim resistors R109/R159 470k → 1M (SX-R-060): about ±15 mV at the FREQ pin instead of ±32 mV, pin at most 144.7 mV at any trimmer setting; refines 50, 79 | confirmed (the user 2026-12-30); drawn 2026-12-30 | [channel-card-filter](channel-card-filter.md) |
| 257 | 100 nF at the logic supply pin (VL, +5 V) of each DG413: C23 at U4, C207 at U108, C689 at U620; added to the routed board, only MODE_A routed again | confirmed (the user 2026-12-30), refined (259: fed through a resistor); drawn and routed 2026-12-30 | [channel-card](channel-card.md) |
| 258 | Master bus summer feedback capacitors C121-C131 100 pF → 47 pF (SX-C-034): 20 kHz loss per summer 0.32 → 0.07 dB; the 10 µF coupling pairs of 172 stay; refines 74, 79 | confirmed (the user 2026-12-30); drawn 2026-12-30 | [master-card-sheets](master-card-sheets.md) |
| 259 | The grounds meet only at the star point: no channel card capacitor joins AGND and PGND directly except the two 2.2 nF; one resistor of about 1 kΩ feeds the six switch chips' +5 V, C410/C411 return to AGND, C511 behind 300 Ω stays; no limit on the master; refines 42, 87, 212, 257 | confirmed (the user 2026-12-30); drawn and routed 2026-12-31 (R508 1 kΩ, net +5V_SW); four buttons on +5V_SW (the user 2026-12-31) | [chain](chain.md) |
| 260 | 100 nF from +5 V to AGND at the logic supply pin (VL) of each of the master's eight DG413s: C238, C338, C434, C522-C524, C644, C766; as 257 | confirmed (the user 2026-12-30); drawn 2026-12-30 | [master-card-sheets](master-card-sheets.md) |
| 261 | An empty input is grounded at its jack: the IN L/MONO jack's tip and ring switch contacts to AGND on the input module (R follows through the normalling), against the loop from the direct output beside the input pins on J1; no part, no channel card change; the raw-rail tolerance of 181 given up on the module's header only; refines 21, 62, 181, 246, 248 | confirmed (the user 2026-12-31); to draw with the module's redraw; other module types **[proposed]** | [input-module](input-module.md) |

## Proposed but not confirmed

(none as separate decisions; see the **[proposed]** parts of the decisions marked above)

## Open items

- [x] SSI2144 supply, headroom and noise (datasheet Rev 3.0, January 2018; facts in SPEC.md section 3)
- [x] Part availability, checked 2026-10-03 (details in the availability notes in `process.md`)
- [x] Simulate one filter channel to set the gain structure (behavioural model; `simulation/filter/README.md`)
- [ ] Breadboard one SSI2144 channel to verify the real chip's distortion, noise and output scale, and pick the drive jumper setting by ear (plan: `simulation/filter/BREADBOARD.md`)
- [x] Fader part (item 48)
- [x] Pin assignment of the 34-pin audio and the power connector (`CHAIN.md`; power 10-pin since 224)
- [x] Chain voltage headroom: raised to about ±20 V nominal (item 40)
- [x] Supply rating for 16 cards (decision 96)
- [x] Master meter scale and segment count (item 49)

## Backlog

The backlog is kept in `docs/ROADMAP.md`. Items moved there by decision: mains supply, an external linear box or an internal supply (decision 101). (Cue/PFL and the channel HPF, decision 217, were in the backlog and are now in the prototype.)
