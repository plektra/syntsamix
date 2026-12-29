# Validation: channel-card, 2026-12-28

Scope: the channel card (schematic, reference netlists, routed PCB at commit 20211d1, simulations, BOM fields). Verdict: nothing found that would damage parts or stop the board from working. Two MAJOR items (low-frequency and top-end response against SPEC section 5; fader temperature rating) and seven MINOR items. Calculations below are the validator's own; none is a bench measurement.

## Findings

### MAJOR 1. Response with the filter bypassed misses SPEC section 5 (20 Hz to 20 kHz within 0.5 dB)

- Location: Input sheet R5/R6 (3k9), C5+C21, C6+C22, C7/C8 (56 pF); Filter sheet R101/R151, C101+C108, C151+C158; HPF sheet R601/R631; Level sheet C221+C235 / R201 (and right channel).
- Requirement: `docs/SPEC.md` section 5, "Performance targets (confirmed)": with the filter bypassed, 20 Hz to 20 kHz within +-0.5 dB.
- Calculation (first-order corners, nominal values, channel card only, master not included), level at 20 Hz:
  - Trim input coupling, 5 uF (two 10 uF in series) into R5 3k9: corner 8.2 Hz, -0.67 dB. Decision 161's "about 3.2 Hz" assumes 10 k loads and does not hold here.
  - FAC node coupling, 5 uF into about 3.2 k in bypass (R101 10k, R601 10k, the level-stage input and R121 100k in parallel): -1.1 dB. With the ladder engaged R101 and R601 give 5 k: -0.42 dB.
  - Level VCA input coupling C221+C235 / R201: -0.11 dB.
  - Total -1.9 dB bypassed and -1.2 dB with the ladder at 20 Hz; -0.89 dB bypassed at 30 Hz; -0.51 dB at 40 Hz. Capacitors at -20 % make it worse.
- At 20 kHz: at maximum trim C7/C8 (56 pF) across about 100.8 k give -1.8 dB; -0.5 dB at about 50 k (about +22 dB gain).
- Also: the trim coupling electrolytics see signal voltage across them at low frequency (3k9 load), a possible source of LF distortion (not calculated, not measured).
- Would resolve it: larger coupling values or lighter loads and a smaller trim feedback capacitor, or a revised SPEC line. A design choice for the board session and the user. Confirm with an AC sweep of the whole path.

### MAJOR 2. Fader is rated to +50 °C; the design inside air is 57 °C

- Location: RV201, SX-POT-001, Bourns PTA6043-2015DPB103 (also the master's RV701, decision 196).
- Evidence: Bourns PTA series datasheet, REV. 08/25, p.1: "Operating Temperature ... -10 °C to +50 °C"; p.4 derating curve. Decision 167: inside air 22 K above room, 57 °C on a 35 °C stage. So the rating is passed whenever the room is above about 28 °C. The list of tightest parts in decision 167 (5) does not include the fader, and `docs/parts.csv` records no temperature for SX-POT-001.
- Dissipation is small (about 22 mW of 250 mW), so this is the mechanical and material rating, not self-heating. The body sits under the panel, inside the case.
- Would resolve it: a `/system` ruling (accept with the prototype's temperature measurement and the maker's word, or a fader with a higher rating), and the figure added to the heat budget.

### MINOR 1. D501 breaks the fire rule "no raw-rail part on the top side within 4 mm of a side edge" (decision 235)

- Location: D501 pad 1 (+20V_RAW), top side, d 110.9, 1.18 mm from the left edge (courtyard 0.58 mm). Also J503 pins 1, 3, 9 (raw rails; header underneath, pins through to the top) 2.9 mm from that edge, and +20V_RAW tracks and vias on F.Cu from 1.5 mm.
- Evidence: decision 235 record ("Rule for the re-placement"; D501 and D503 then about 8 mm inside); `hardware/channel-card/CHECKLISTS.md` line 8 ("check it after the re-placement"). The re-placement moved D501; no note of the check found. D503 is at 4.17 mm (passes).
- Effect: the underlying 5 mm distance to wood still appears to hold with decision 242's frame (card edge 8.5 mm from the wood; about 7.8 mm estimated from D501 to the relief lip), so this is rule and checklist non-compliance rather than a shown hazard.
- Would resolve it: move D501 inward, or restate the 4 mm rule for the 40 mm strip with the lip distance worked out.

### MINOR 2. Button switches have 8 K margin at the design air temperature and are missing from the tightest-parts list

- Location: all GPBS850L (SX-SW-001).
- Evidence: GPBS850L Rev 2: operating -25 to +65 °C, against 57 °C inside air (decision 167) and about 62 °C estimated for 16 cards (27 K rise). `ARCHITECTURE.md` / decision 167 name the 0 to +70 °C ICs only.

### MINOR 3. BOM fields and part register incomplete

- Schematic symbols without Manufacturer / MPN / Supplier / SupplierPN (netlist export): JP101/151, JP102/152, J301/302, JP182, D1-D4, D507, the 24 1N4148W, D505/506, D6-D9 (D187 has them); SupplierPN on J181/182, RV1, RV301/302; MPN or supplier fields on U2/U3/U104-106/U202/U203, U4/U108/U620, U103, U405/406, U401/404, U204/207, RV201, RV184, RV202, Q301.
- `docs/parts.csv`: SX-D-007 has no manufacturer, MPN, supplier or RoHS source (RoHS is invariant 9); SX-CONN-004, -005, -006, -030 likewise. SX-IC-004, -005, -006, -009 say the orderable MPN is still to verify.

### MINOR 4. OFFSET trimmer range can take the ladder input past its figures

- Location: RV101/RV151.
- The about +-32 mV trim range adds to the soft clip's 139.6 mV maximum at the ladder input: up to about 172 mV if a trimmer is left at an end, against the 150 mV input range of the SSI2144 datasheet (Rev 3.0). Within +-10 mV (a normal setting) it does not matter. A setup-note item.

### MINOR 5. DG413 logic supply pins have no nearby decoupling

- Location: U4, U108, U620 pin 12 (VL, +5 V).
- The nearest +5 V to ground capacitor is C305: 69 mm from U4, 17 mm from U108, 19 mm from U620 (board file). +-15 V are decoupled. Low risk with static logic, but a disturbance on +5 V reaches the switches' level shifters.

### MINOR 6. A button soldered in rotated by 180° fits and inverts its function

- Location: all SW_Latching_8.5x8.5mm_CW_GPBS850L positions (hand soldered).
- The pin pattern is 180° symmetric. Rotated, the contacts closed at rest (switch 1-2, 4-5) land on board pads 5-6 and 2-3, which the design treats as "pressed". The only key is a small body feature, and `CHECKLISTS.md` has no orientation item.
- Would resolve it: an orientation check on the assembly checklist.

### MINOR 7. Stale comments

- `hardware/channel-card/scripts/input_wired.py` lines 9 and 93: "150 Hz low-cut" (it is 101 Hz; the decision says 100 Hz).
- `hardware/channel-card/scripts/routing_build.py` line 9: SC send "44.2 kΩ each, (L+R)/2" (the netlist has 47 k, about 0.47).

## Checked and OK

Tool runs:
- All `_build.py` and `check_netlist.py`: input 50, chain 29, filter 102, hpf 59, level 63, meter 46, routing 59 nets, 0 problems, no duplicate references.
- ERC (all severities): 0 errors, 0 warnings.
- DRC with schematic parity: 0 unconnected, 0 parity; 43 violations, all of known kinds (35 silk over copper, 2 silk edge, 2 NPTH in courtyard, 2 IDC footprint mismatch for the 1.1 mm drills, 2 J181/J182 barrel holes in keep-outs).
- Board: 563 footprints, outline 318.05 x 33.05 mm; no vias on SMD pads (`layout_report.py`).
- `simulation/` level, cutoff, filter, sidechain, noise-budget, bus-noise, balance: rerun in a scratch copy, output identical to the committed results; `filter/hpf.py` runs.
- `power_budget.py` and `system_power_budget.py`: match the netlist part counts and `ARCHITECTURE.md` (channel +-15 V typ 149/131 mA, max 294/255 mA; LM317 1.44 W, LM337 1.25 W).

Part facts (maker's datasheet):
- SSI2144 pinout, supply rating, ladder capacitors, Q VCA per Figure 9, output polarity; Q control current 279 uA open, 480 uA with JP182 fitted (Rev 3.0).
- SSI2162 pinout, input RC, current-output inversion, control range and absolute ratings; SSOP-10 footprint against PODPSSL10 (Rev 1.2).
- DG413 pinout and truth table; select logic of U4, U108, U620, U303 (Vishay 61564 Rev B).
- CD4052B pinout and channel mapping of U302-U304; signals inside VEE..VDD (VEE about -6 V).
- LM13700 pins and ratings; unused buffers' inputs grounded. LM339 pin pairs and LED mapping.
- LM317 / LM337 pinouts, output 15.11 V, protection diode directions; 78L05G-AB3-R pin order (UTC QW-R101-001).
- GPBS850L contacts and footprint numbering (Rev 2). Bourns PTA pin ends; on the board RV201 pin 1 is toward the front and pin 3 toward the rear, so pushing the fader away raises the level (correct).
- TVS H24VND3BA 24 V bidirectional; BZT52C11 and BZT52C6V2 ranges.
- DNP parts (R206, R610, R616, R640, R646, R663) are flagged DNP.

Circuit math and netlist intent:
- Receiver topology, low cut 101 Hz Q 0.70, trim gain -13.5 to +28.3 dB.
- Cutoff summer 17.1 to 20.8 mV/oct; CV OUT 1 V/oct into 50 k.
- HPF loop sign and stability (1/Q = 1.61 g - 0.303, Q 2.7 with JP182 open), 198 mV/oct (values remain **[proposed]**).
- BALANCE adder gains and direction (clockwise cuts left); MUTE +4.5 V; DUCK 10.1 dB/V; fader law top +10 dB, breakpoints about 45 % and 19 %.
- Meter thresholds 5.46, 3.43, 2.47, 1.73, 0.99, 0.54, 0.17, 0.054 V (decision 43).
- Electrolytic polarities, rail clamps, VEE zener, diode directions on CV OUT and direct outputs.
- Pot directions (CUTOFF, TRIM, AUX, CV AMT, RESONANCE, BALANCE) against the Alpha footprint's pin order.
- Every IC's +-15 V decoupled; unused op-amp units tied; no floating op-amp inputs found.
- J1 matches `INPUT-MODULE.md`; J501 matches the `CHAIN.md` audio table; J503 matches decision 224.
- L/R crosstalk through R194 near cutoff at high resonance is already recorded in decision 200's record (SPEC's -80 dB applies with the filter bypassed).
- Layout: ESD parts 0.5 to 1.3 mm from their ground vias; supply track resistances small (+5 V 1.2 ohm worst, PGND 1.0 ohm worst, +-15 V pieces below 0.13 ohm).

## Not checked

- Bench behaviour: breadboard tests, HPF values (proposed, test 15), noise, THD, click-free switching, crosstalk on the board.
- Direct output into the input pins (J1 pins 1/3 and 12/10, ribbon and module): already raised by the board session for `/system` (`STATUS.md`); not analysed here.
- Coupling between the long parallel runs on the PCB (for example PFL_ACT beside QLIM, 58 mm) and the L5-plane feeds; no field or coupling calculation made.
- Thermal estimates (heat budget coefficients), mechanical fit, panel art, light shrouds.
- JLCPCB order files (BOM and placement rotation), stock.
- Drawings not read against the footprints: Alpha dual and single pots and the `-0057` codes, PJ398SM jacks, Würth and Adam Tech headers, the SMD electrolytics, LEDs: UNVERIFIED.
- MMBT3904, TL072, TL062, NE5532, OPA2171 were checked for supply range and pin use only, not every absolute maximum.
