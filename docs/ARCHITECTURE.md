# Architecture

The system-level view: how the boards fit together, the numbers that cross board boundaries, and the invariants no board may break. Owned by `/system` sessions; board sessions read it but do not change it. Every figure names its source; **[estimate]** marks a figure not yet backed by a budget script or a measurement.

## System diagram

```
 DC brick 24 V (Class II, floating output)
      │
 ┌────▼──────────┐  power ribbon (10-pin)  ┌──────────────┐
 │ Power board   ├────────────────────────►│ Master card  │◄── star point: AGND-PGND join (net tie)
 │ buck/inverter │                         │ ±15 V, +5 V  │──► main out (DRV135), booth, phones,
 └──┬─────────┬──┘                         │ bus summing, │    AUX sends/returns, SC EXT jack
    │ chain 1 │ chain 2 (full-size only)   │ compressor   │
    │ power   │ power                      └──────▲───────┘
    ▼         ▼                                   │ audio cable (34-way), multi-drop past all cards
 cards 1-8   cards 9-16                    ┌──────┴───────┐   ┌──────────────┐
 (each card regulates ±15 V, +5 V)         │ Channel card ├───┤ Channel card ├── ... up to 16
                                           └──────▲───────┘   └──────────────┘
                                                  │ 12-pin header
                                           ┌──────┴───────┐
                                           │ Input module │ (passive, jacks)
                                           └──────────────┘
```

The diagram is not to scale: left to right the unit holds the channel strips, the master section (140 mm) and the power bay (35 mm) (decisions 109, 162, `MECHANICAL.md`); chain 1 feeds the group next to the master. Each channel card has one audio and one power header on multi-drop flat cables in 8-card sections; audio sections join through a coupler board, each group of 8 has its own power section (decisions 38, 80, 175). The prototype has 4 channel cards on chain 1, fed by the small power module (master and chain 1 headers, up to 8 cards, decision 185); chain 2 belongs to the full-size module, designed after the prototype cards are measured (decision 96).

## Interfaces (contracts)

| Interface | Document | Between |
|---|---|---|
| Audio ribbon, 34-pin | `docs/CHAIN.md` | master card, every channel card |
| Power ribbon, 10-pin (decision 224) | `docs/CHAIN.md` | power board, master card, channel cards |
| Input header, 12-pin (2x6 IDC, decision 181) | `docs/INPUT-MODULE.md` | channel card, input module |
| Strip envelope, panels, frame | `docs/MECHANICAL.md` | every board, panels, frame |

## Cross-board budgets

### Power

Sizing rule (decision 96): a card's own parts are sized for its worst case (every IC at datasheet maximum, every LED lit, full signal load); parts shared by many cards (the power board converters, ribbon pins) for IC quiescent current at typical × 1.5 plus the use-dependent loads at their maximum. All figures at 20 V raw from `tools/system_power_budget.py`, which runs both cards' `power_budget.py` (rerun 2026-12-28 with the BALANCE control of decision 227, the V/OCT change of 230 and the direct output of 241, and the master's booth output of 245, as drawn, on top of the channel HPF of decision 217; the HPF's circuit values are **[proposed]** until breadboard test 15, so the channel figures may still move a little). The 1.5 factor is a judgment until the prototype cards are measured.

| Item | Value | Source |
|---|---|---|
| Raw rails | ±20 V nominal, unregulated in general; on the prototype from non-isolated converters on the power board (TPS54560 buck and inverter), the 24 V brick providing the isolation; regulated at 20 V there, at most about 20.4 V with divider and reference tolerance **[estimate]**; every source must keep them below 22 V, the ESD TVS standoff on the input header (decision 210) | decisions 40, 60, 81, 100, 156, 210 |
| Raw rail minimum under load | about 19 V: the master's relay drop-out comparator trips at 17.9 V; the LM317 needs about 2 V headroom above 15.1 V | decisions 92, 95 |
| Local rails on every card | ±15.1 V (LM317/LM337), +5 V (78L05 on channel cards, fed from +15.1 V through 300 Ω, decision 193, L7805 on the master); channel cards also VEE about −6.2 V for the CD4052B switches (10k and zener from −15 V, about 0.9 mA returning to AGND, not on the ribbons) | decisions 78, 87, 183 |
| Channel card load (+15 / −15 V) | typical 149 / 131 mA; worst case 294 / 255 mA; sizing 234 / 198 mA (TL072 receiver; CD4052B VEE zener, decision 183; +KNOB LED, decision 197; Q current with JP182 fitted, decision 200; the HPF of decisions 217 and 220 as drawn, about +33 mA per rail typical and +52 mA worst case; BALANCE, decision 227, with 230: +5 / +4 mA typical and +10 / +7 mA worst case; the direct output, decision 241: up to 0.7 mA into a recorder) | decisions 96, 102, 123, 143, 197, 200, 217, 220, 227, 230, 241, `hardware/channel-card/scripts/power_budget.py` |
| Master card load (+15 / −15 V) | typical 314 / 234 mA; worst case 625 / 491 mA; sizing 548 / 426 mA (ducking LED, decision 199; beat LED, decision 221; booth output, decision 245, as drawn: +16 / +7 mA typical, +27 / +18 mA worst case) | decisions 95, 96, 103, 125-128, 146, 148, 173, 199, 221, 245, `hardware/master/scripts/power_budget.py` |
| Prototype, 4 cards + master | sizing 1.48 / 1.22 A, about 54 W (typical 0.91 / 0.76 A, 33 W; worst case 1.80 / 1.51 A, 66 W); small power module (master and chain 1), converters about 2 A per rail | decisions 96, 100, 123, 143, 146, 148, 173, 185, 217, 227 |
| Full size, 16 cards + master (full-size power module, still to design) | sizing 4.29 / 3.59 A, about 158 W (typical 2.70 / 2.33 A, 101 W; worst case 5.33 / 4.57 A, 198 W, not used for sizing) | decisions 96, 123, 143, 146, 148, 173, 217, 227 |
| Brick (24 V, Class II, floating, R7B plug) | prototype Mean Well GSM120B24-R7B (120 W); full size GSM220B24-R7B (221 W): about 175 W at sizing and 220 W at worst case into the brick at about 90 % conversion **[estimate]**, 79 / 100 % of its rating with the booth output (79 / 99 % before it, 76 / 96 % before BALANCE, 60 / 80 % before the HPF); kept as provisional until the prototype is measured, and every new channel feature states its effect on this row (decision 231) | decisions 100, 145, 217, 227, 231, `tools/system_power_budget.py` |
| Power ribbon | 10-way, three conductors per rail and four for PGND (decision 224; two per rail on the former 8-way ribbon); one multi-drop section per group of 8 cards (decision 175); for a full group of 8 about 0.62 A per conductor from the feed at sizing, the figure decision 96 sizes shared parts by, and 0.78 A at worst case (0.40 A typical); the prototype's 4 cards 0.31 A at sizing and 0.39 A at worst case; the master's own ribbon 0.21 A at worst case; about 0.10 A per contact at each card's socket; connectors and cable rated at least 1 A per contact (Würth 61201023021 IDC socket 1 A, no conditions stated; header 61201021621 3 A at 25 °C; WR-CAB 10-way flat cable, `SX-WIRE-007`, 1 A max, decision 178, no derating figure): a full group uses 62 % of the rating at sizing and 78 % at worst case, the margin for the inside air of about 60 °C | decisions 80, 96, 175, 178, 217, 224, 227, `tools/system_power_budget.py` |
| Capacitance on each raw rail at switch-on | about 0.37 mF (prototype), 1.2 mF (full size), plus about 0.76 mF on the power board; the start-up ramp on both converters holds the brick at about 54 W while charging it (rails at 19 V about 40 ms after switch-on; bench check in `hardware/power/STATUS.md`) | system validation, finding 6; decision 100, `hardware/power/scripts/startup_sim.py` |

### Heat

| Item | Value | Source |
|---|---|---|
| Dissipation inside, typical at 20 V | channel card 5.6 W (5.4 W before BALANCE, 4.1 W before the HPF of decision 217), master 11.0 W (after decisions 173, 221 and 245), power board loss at about 88 % **[estimate]**, until the power board session reports the converters' efficiency: about 38 W (prototype), 63 W (8 cards), 114 W (16 cards) | decisions 167, 173, 217, 221, 227, 245, `tools/heat_budget.py` (rerun 2026-12-28 with the booth output drawn) |
| Inside air | design point 22 K above room temperature (57 °C on a 35 °C stage), up to 8 cards (decision 167); the estimate with the HPF, BALANCE, wooden cheeks (234), the power bay's 46 holes (250) and the 40 mm strips and 104 mm rear of decision 242 is 22 / 24 / 26 K for 4 / 8 / 16 cards (22 / 25 / 27 K before decision 250) (sealed box 26-35 K; 24 / 27 / 30 K with the 84 mm rear of 240), so it is at the design point for the prototype and over it from 8 cards (19 / 22 / 23 K before the HPF); design point and vents kept until the prototype is measured (decision 223) | decisions 167, 223, 250, `tools/heat_budget.py` (coefficients **[estimate]** until the prototype is measured) |
| Vents | perforated bottom cover (round holes at most 3 mm); nine 2 × 15 mm slots in the top row of each channel rear strip (about 2.7 cm², decision 242), slots in the master's rear piece, 46 round holes of 3 mm above the jack and rocker in the power bay's (about 3.2 cm², decision 250); slots at least 15 mm in plan from any part on 24 V or the raw rails; none in the cheeks or top panels | decisions 167, 235, 242, 250, `MECHANICAL.md`, Ventilation |
| Tightest parts | GPBS850L buttons, −25 to +65 °C: 8 K above the design air (about 4 K at the 61 °C estimated for 16 cards); 0 to +70 °C ambient (TL072CDT, NE5532, TL062C, LM339, LM13700) and the product's PS60-1 fader (−10 to +70 °C, decision 252; the prototype's Same Sky fader is rated to +75 °C, decisions 253, 255): about 13 K above the design air; about 13 K above the estimated air with 4 cards and 11 K with 8 cards on a 35 °C stage | decisions 167 (datasheets in its record), 252, 253 and 255, `tools/heat_budget.py` |
| Channel regulators at 57 °C air (no heatsink, copper stitched into an inner supply layer of the 6-layer card, decisions 110, 204, 238) | LM317 D²PAK about 103-115 °C worst case (1.44 W on 32-40 °C/W, with the HPF and BALANCE), LM337 about 97-107 °C (1.25 W), within 125 °C **[estimate]** (3 K more at the 60 °C estimated for 8 cards, decisions 242 and 245); 78L05 SOT-89 about 95 °C worst case (0.107 W at about 357 °C/W behind R506/R507) **[estimate]**, UTC absolute maximum 150 °C | `hardware/channel-card/scripts/power_budget.py`, `docs/parts.csv` (SX-IC-012, SX-IC-022), hand calculation 2026-10-21, rechecked 2026-12-02 (decision 204) and 2026-12-10 (HPF load) and 2026-12-19 (BALANCE load), same thermal resistances; decision 193 |
| Master heatsinks at 57 °C air | Wakefield 637-10ABPE (12.67 °C/W): LM317 TJ about 114 °C at the worst-case 3.06 W (with the booth output of decision 245), 86 °C typical, within the 125 °C rating (decision 174's limit; 95's 100 °C would need about 8.8 °C/W) | decisions 167, 173, 174; `tools/heat_budget.py`, `hardware/master/scripts/power_budget.py` |

### Signal levels

| Item | Value | Source |
|---|---|---|
| Nominal level | +4 dBu | decision 46 |
| Internal maximum | about +20 dBu (±15 V rails) | decision 46 |
| Balanced outputs | up to +24 dBu | decisions 46, 83 |
| Soft-clip onset | about +14 dBu (channels and master bus) | decision 64 |
| Inputs | line levels up to hot Eurorack (±12 V peak); receiver at G = ½ | decisions 25, 33 |
| Buses | current summing: each card drives each bus through 22 kΩ, the master sums with 22 kΩ feedback (unity per channel) | decisions 74, 79; `CHAIN.md` |
| Meters | 0 = +4 dBu; master clip about 3 dB below the internal limit | decisions 43, 49 |

### Noise

SNR at the main output against +4 dBu, A-weighted, master fader at 0 dB (decision 232). Calculated from typical datasheet figures, not measured **[estimate]**.

| Condition | Target, 16 channels | Calculated, 4 / 8 / 16 channels | Source |
|---|---|---|---|
| Every fader down | at least 90 dB | 95-98 / 93-96 / 91-95 dB (range: the SSI2162 at full attenuation is not specified) | decision 232, `simulation/noise-budget/`, typical datasheet figures |
| Every channel open at 0 dB, filters bypassed | at least 85 dB | 94 / 91 / 88 dB | same |
| Every channel open at 0 dB, ladders engaged | at least 78 dB | 86 / 83 / 80 dB | same; ladder −89 dBu A per channel at the default hot drive, `simulation/filter/README.md`; medium drive (jumper, decision 50) about 4 dB worse, under the target at 16 channels; the HPF is calculated quieter than the ladder |
| Compressor fully wet, nothing playing, four ladder channels on COMP | none | 76 dB at +10 dB of makeup, 64 dB at +22 dB | same |

### Chain lines (audio ribbon)

| Line | Driven by | Read by | Notes |
|---|---|---|---|
| MAIN, COMP, AUX1, AUX2, CUE (L/R) | each channel card (22 kΩ) | master summing amps | |
| SC | channel cards with SC send on | master sidechain | mono, pre-fader, pre-mute |
| SC_ENV | master card, low impedance (follower on a negative DEPTH, feedback after 100 Ω) | channel cards and AUX returns with DUCK on, 30 kΩ into a virtual earth (decision 153) | 0 V = no ducking; −1 V = 10 dB, 0 to −4 V; BAT54 clamp keeps it below about +0.3 V (decisions 97, 104) |
| PFL_ACT | any channel PFL, the master's SC listen (open collector, active low) | master headphone switch, PFL LED, beat LED enable (decision 216) | pulled up to +5 V on the master (bus sheet); drivers pull to PGND (decision 98) |
| FLT1, FLT2 (L/R) | nobody on the prototype; channel cards (22 kΩ, U302) when used | nobody on the prototype; master summing amps when used | formerly SPARE2 to SPARE5: reserved stereo filter buses (decision 192), unselected by each card's default jumper; master ties them to AGND through 100 Ω; no spare lines remain |

## Invariants

1. **Channel independence:** no channel card depends on another; slots are identical; any number of cards from 1 to 16 works (decisions 30, 46).
2. **One star point:** AGND and PGND join only on the master card; jack sleeves to their card's AGND (the master's rear jacks through the row-board ribbon grounds, decision 163; the main output XLRs' pin 1 and shells through their leads, decision 244; a CV patch cable between channel cards joins AGND to AGND, decision 166); frame bonded at the star point only, through the ground-lift switch on the master's input row board (J903 pins 25/26) (decisions 42, 61, 87, 163). The join is at DC and in the audio band: each card also has two 2.2 nF C0G capacitors between its AGND and PGND planes for ESD (decisions 210, 212). No other capacitor on a channel card joins the grounds directly: decoupling returns to its own supply's ground, and a chip that straddles both is fed through a resistor (about 1 kΩ; exceptions in `CHAIN.md`) (decision 259).
3. **Local regulation:** every card regulates its own rails from the raw chain voltage; no regulated rail crosses a ribbon (decision 40).
4. **Ground currents:** LEDs, logic (including the PFL_ACT drivers and button pull-downs) and regulator input capacitors return to PGND; audio returns to AGND (`CHAIN.md`, decision 98).
5. **Contracts change only by a confirmed decision:** `CHAIN.md`, `INPUT-MODULE.md`, `MECHANICAL.md` and the budgets above.
6. **Part facts are verified:** every pinout and limit comes from the maker's datasheet, recorded in `docs/parts.csv`.
7. **Every sheet is double-entry:** a drawing script and an independent reference netlist, checked pin by pin, with ERC 0/0.
8. **Floating supply:** whatever feeds the power ribbons has a DC output floating from mains earth (Class II brick on the prototype); PGND is earthed nowhere except through the master card's star point and the ground-lift switch, and the star point is the only ground reference (decision 101).
9. **RoHS:** every component and every board complies with RoHS 2011/65/EU as amended by (EU) 2015/863; boards are fabricated and assembled lead-free (lead-free HASL or ENIG, lead-free assembly and hand soldering). Parts with a maker part number carry a `RoHS: <source>` in `docs/parts.csv` when chosen; standard passives get theirs when the BOM is fixed (decisions 116, 122).
10. **ESD (IEC 61000-4-2, ±4 kV contact, ±8 kV air, criterion B):** every jack contact that reaches an active part is clamped where it enters the board holding that part (inputs: one system-wide bidirectional TVS type, standoff at least 22 V, ahead of the existing ≥ 10 kΩ; outputs: diodes to ±15 V on the jack side of the series resistor); jack sleeves straight into the AGND plane; pot and fader frames to AGND through a solder jumper (open for metal panels); no exposed copper under panel openings; every CMOS logic input fed from a jack, a button or a chain logic line behind a series resistor at the pin (chain-line levels and pull-ups unchanged; analog switch terminals on the chain audio buses exempt, decision 212); DO_L/DO_R are clamped on the card as outputs (D304-D307, decision 241); the input module and the rear row boards stay passive (decisions 210, 212).
11. **REACH:** the SVHC status of every component and every other article in the product (bare PCBs, solder, wire, enclosure, panels, knobs, printed parts) is known and recorded: `REACH: <source, Candidate List date, SVHC none | substance>` in `docs/parts.csv`, collected when the BOM is fixed and refreshed against the current Candidate List before each production batch. An SVHC above 0.1 % w/w of a single component does not block the part; it is recorded and declared (Article 33 customer information, SCIP notification) (decision 213).

## Open system items

- Mechanical (`/system mechanical`; open list in `MECHANICAL.md`, Open): the rear boards for the vertical PJ-612G jacks of decision 248 (one upright board per input module and one for the master's rear **[proposed]**; the 19.7 mm row pitch and the 104 mm rear of decision 242 were sized from the NYS216) after the samples; the bottom cover's make and its fixing at the tilted rails; the cheeks' construction (decision 234) with the lip figures of decision 251; the input cable's reach and the chain cables' end-segment lengths at the layouts; still **[proposed]**: legend wording, the logo placement on the power bay (207), regulators under the fader; then the full-size cooling after the prototype measurement. Settled: strip values (205, 242), panel art (207), knobs (208), fader caps, slot and screws (255), frame and rear (160, 162, 240, 242), fire rules (235, 251).
- Chain cable (decisions 175, 178, 224): the power ribbon is 10-way since decision 224, so a full group of 8 stays at 0.78 A per conductor at worst case against the 1 A parts; Würth publishes no derating figure, so the feed socket's temperature rise is measured on the first full group of 8; mid-cable use of the Würth sockets and the 2x5 socket's dry fit in the input header are checked on the first delivery (`CHAIN.md`, Points still open). The 2x5 headers are drawn on all three boards (2026-12-12). Still to do: "±20 V, NOT EURORACK" in the silkscreen at the channel and master layouts (done on the power board) and a warning in the user documentation.
- RoHS gaps before the first PCB order (decision 122; audit done 2026-10-09, `docs/reviews/2026-10-09-rohs-audit.md`): the declaration for the AS3046D (master) (the Alpha pots are cleared by Taiwan Alpha's general declaration, decision 124; the SSI2144 and SSI2162 by an SGS package report via Electrokit, decision 164); rows with no part chosen yet get their source when chosen. Printing filaments (decision 255): no statement yet for Prusament PETG V0 (SX-MECH-009) and Bambu PETG Translucent (SX-MECH-010), to ask before parts for the build are printed. The end-of-life parts are gone (THAT1646: DRV135UA, decision 125; ERA-V33J102V: plain resistors, decisions 141 and 149).
- REACH statements before the first units are sold (decision 213; first survey 2026-12-05, `docs/reviews/2026-12-05-reach-audit.md`): per-part lookups at the makers that offer them and email requests to the makers with nothing public, when the BOM is fixed; rows for the non-electronic articles; the audit runs with the RoHS audit.
- ESD (decision 210): each board applies invariant 10 at its layout (parts chosen in /board sessions, footprints for every protection part); test the prototype at bring-up with an ESD simulator; the lift network's capacitor value checked on the master's input row board; whether the PJ398SM bushing is the sleeve, checked with a meter.
- Decoupling between the grounds (decision 259): drawn and routed on the channel card 2026-12-31 (R508 1 kΩ, C410/C411 to AGND). 70 mA of headphone current at 10 kHz gives about −126 / −111 / −96 dBu on MAIN at 4 / 8 / 16 cards, below the bus noise **[estimate]** (`simulation/ground-coupling/`); crosstalk check at bring-up.
- Direct output beside the inputs on J1 (decision 261): settled by grounding the empty L/MONO jack on the input module, to be drawn with its redraw; calculated loop gain below −100 dB with the input empty, −32 dB from a 1 kΩ source at 5 pF **[estimate]** (`simulation/input-loop/`); oscillation check at full trim and full resonance at bring-up.
- Beat LED (decisions 216, 221): drawn and in the budgets above (2026-12-10); its behaviour on real synth sounds is still to check on the bench (`hardware/master/CHECKLISTS.md`, Breadboard).
- Channel HPF (decisions 217, 220; drawn 2026-12-10): in the budget rows above; its circuit values are **[proposed]** until breadboard test 15, so the channel figures may still move a little. Its panel row (decision 222), the power ribbon (224) and the heat design point (223) are settled.
- Full-size brick (decisions 145, 231): with the HPF and BALANCE the GSM220B24 runs at about 79 % of its rating at sizing and, with the booth output (decision 245, drawn), about 100 % (220 W) at worst case **[estimate]**. It stays as the provisional choice; the prototype's measured current and converter efficiency settle it before the full-size power module is designed. Until then every new channel feature brings its effect on the brick. `tools/heat_budget.py` assumes 88 % conversion where this row assumes 90 %: at 88 % the worst case is about 102 %, so the power board session's efficiency report settles both.
- Noise (decision 232): the figures are calculated. To verify: the ladder's noise (breadboard test 6), the SSI2162's noise at full attenuation (not in its datasheet) and the prototype's 4-channel figures; the compressor's makeup hiss is judged by ear on the prototype.
- Heat (decision 167): with the HPF, BALANCE, wooden cheeks (234), the power bay's 46 holes (250) and the 40 mm strips and 104 mm rear of decision 242 the estimate is 22 K above room for the prototype's 4 cards and 24 K for 8, against the 22 K design point; the tightest parts keep about 13 K (4 cards) and 11 K (8 cards) on a 35 °C stage. Design point and vents stay until the measurement (decision 223): a result above 22 K brings the vents or the design point back to /system before a build of more than 4 cards. Measure the prototype (one hour, every LED lit) to replace the convection estimates; the full-size cooling follows.
- Fader (decisions 252, 253, 255): the prototype's faders, channels and master, are the Same Sky PTNS2-6015M-B10 (−10 to +75 °C, 10,000 cycles, marked for a later substitute); the product's is the TT Electronics PS60-1 on the same footprint (−10 to +70 °C; a 15 or 17.3 mm lever is a factory order of 600 pieces or more today). Open: at bring-up the fader body is measured above the regulators.

Earlier items are closed: the system validation `docs/reviews/2026-10-06-system.md` findings 1, 2 and 4-7 are settled by decisions 96-99 and wording fixes, finding 3 (R421 footprint) by the master card fix in bad26be.
