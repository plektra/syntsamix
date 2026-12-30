# Continue from here

Project-level handoff, updated 2026-12-30 (/system mechanical: decision 255, faders; before, 2026-12-29: handoff tidied; the session history that stood here is in `git log` and in each board's `STATUS.md`). Read `CLAUDE.md` first. Board detail lives in each board's `STATUS.md` and `CLAUDE.md`; shared schematic workflow in `hardware/CLAUDE.md`; decisions in `docs/decisions/` (start at `INDEX.md`; area files hold short current rulings, `record/` the full text, decision 154).

**Where it stands:** every schematic is drawn (ERC 0/0). The channel card is routed as a 6-layer ENIG board (decisions 238, 239) with the direct output in the layout (241, 247) and was validated on 2026-12-28 (`docs/reviews/2026-12-28-channel-card.md`): MAJOR 1 is fixed by values (decision 249), MAJOR 2 by the prototype fader (Same Sky PTNS2-6015M-B10, decision 253, after 252). All validator findings of the channel card are closed (2026-12-30; MINOR 4 and 5 by decisions 256 and 257; `hardware/channel-card/STATUS.md`, Next 3h). The rear boards (input module, master rear) wait for the HOOYA PJ-612G samples (decision 248).

## Boards

| Board | Schematic | PCB | Status file |
|---|---|---|---|
| Channel card | done, ERC 0/0 (HPF, BALANCE, direct output drawn; HPF values **[proposed]** until breadboard test 15) | routed 2026-12-21 on 6 layers, 566 parts, DRC clean; validated 2026-12-28; all findings closed 2026-12-30 | `hardware/channel-card/STATUS.md` |
| Input module | done as two row boards (decision 246), ERC 0/0, but out of date since the jack change of decision 248: redrawn after the PJ-612G samples, as one upright board **[proposed]** | not started | `hardware/input-module-6p3/STATUS.md` |
| Master card | done, ten sheets, ERC 0/0 (booth output 245, ESD parts 226, 2×5 power header); open: RV701's fields (the Same Sky fader, decision 255), the coupling pairs' loads after decision 249 | not started; waits for the rear boards | `hardware/master/STATUS.md` |
| Master rear boards | not started: wait for the PJ-612G samples and the one-board question (decision 248; pinouts today by decision 163); the ground-lift switch on it is the GPBS850L button with a tall captive cap (decision 254) | not started | `hardware/master/STATUS.md` |
| Master XLR board (decision 244) | done 2026-12-28, ERC 0/0 | done (54 × 31 mm), reviewed; not ordered until decision 248's one-board question is settled | `hardware/master-xlr/STATUS.md` |
| Power board | done, four sheets, ERC 0/0 | done; rebuilt 2026-12-12 with the 2×5 headers (decision 224), reviewed by the user 2026-12-20; the three SMD capacitors of decision 236, placed after that review, wait for the user's look (its `STATUS.md`, Waiting) | `hardware/power/STATUS.md` |
| Chain coupler | not needed for the prototype; drawn before the first build of more than 8 cards (decision 175) | not started | (none yet; `docs/MECHANICAL.md`, Chain headers) |

Decisions 1-257; last pushed commit: see `git log -1`.

## Order of work

Done and no longer listed: the decision 97/98 board changes, the channel schematic touch-ups, the RoHS audit (2026-10-09), the chain cable design (decisions 175, 178, 224), the power board PCB, the channel HPF, BALANCE, beat LED and direct output schematics.

1. **Channel card PCB** (`hardware/channel-card/STATUS.md`): validator findings closed 2026-12-30; the card waits for the order of item 6. The HPF's circuit values and the provisional filter values wait for the breadboard (item 2). The fader's order code and delivery checks are in its `CHECKLISTS.md`.
2. **SSI2144 breadboard**, in progress (`simulation/filter/BREADBOARD.md`, results in its tables; lessons in `simulation/CLAUDE.md`). Done: tests 1, 3, 12, 13 (pin range, 2026-12-26) and 14; filter values settled by decisions 218 and 219; the V/OCT trimmer stays on the prototype (a fixed value is **[proposed]** for the product). Next: test 10 (fader law, no soldering). Tests 4, 6 and 7 need the audio interface with REW. Test 15 **[proposed plan]** (one side of the channel HPF on its own board) waits for the fourth Electrokit order (placed 2026-12-30) and settles the HPF's values.
3. **Jack samples (decision 248):** when the 50 PJ-612G arrive, the checks in `hardware/input-module-6p3/CHECKLISTS.md`; then the user decides on one upright board per input module and one for the master's rear (both **[proposed]**), /system rewrites the contracts (below), and the input module is redrawn.
4. **Master card:** RV701's fields (decision 255), the coupling pairs against their real loads (decision 249), the breadboard items in `hardware/master/CHECKLISTS.md` (beat LED on real synth sounds, +22 dB makeup check); the rear boards after item 3; then its panel draft review and the PCB (audio header at the channel card's position, decision 203; heatsink zone, decisions 176, 188).
5. **Input module PCB** after items 1 and 3; it reports the cable reach and its height to /system.
6. **One JLCPCB order for all boards** stays the plan. Before it: the RoHS gap (AS3046D declaration), the BOM's `REACH:` entries (decision 213), `/cost` with the rear boards and the wider panels.
7. **Prototype bring-up:** the heat measurement of decision 167 (probe at the master heatsinks, over the middle channel card and at the fader body above the regulators; one hour with every LED lit), which replaces the estimates in `tools/heat_budget.py` and settles the full-size cooling; measured current and converter efficiency for the full-size brick (decision 231); the ESD-simulator test (decision 210); the noise figures (decision 232); power board EMI on the first boards (`hardware/power/CHECKLISTS.md`, "Bench, first boards").

## System

Cross-board budgets, chain lines, invariants and the open system items: `docs/ARCHITECTURE.md` (budgets rerun 2026-12-28: prototype sizing 1.48 / 1.22 A, 54 W; full-size brick about 79 / 100 % at sizing / worst case, provisional by decision 231; inside air 22 / 24 / 26 K for 4 / 8 / 16 cards against the 22 K design point of decision 167; power ribbon for 8 cards 0.62 A per conductor at sizing, 0.78 A at worst case). Contracts: `docs/CHAIN.md`, `docs/INPUT-MODULE.md`, `docs/MECHANICAL.md` (its open list is in its section Open). Flags from board sessions sit under "For /system" in each `STATUS.md`. Validator and cost reports: `docs/reviews/`.

Open for the next /system sessions (mechanical topics that need no parts: the bottom cover and the cheeks' construction, both under Waiting below, the top panels' legend wording and the logo's place; also the button cap lighting, channel `STATUS.md`, Waiting on others):

- **AGND to PGND through the +5 V capacitors (2026-12-30, architect review):** the channel card couples the grounds with about 600 nF per card, more than invariant 2 and `CHAIN.md` say; accept and correct the wording, or change the +5 V return (channel `STATUS.md`, For /system).
- **Ground-lift button (decision 254):** `MECHANICAL.md` Rear connectors (an 8.4 mm square hole), the rear legend, and how the star and CHASSIS conductors reach SW901 on the upright board (master `STATUS.md`, For /system); with the rear boards below.
- **Rear boards after the jack samples (decision 248):** if one upright board is confirmed, these change together: `INPUT-MODULE.md` (module position, cable table; decision 246's output board and third socket fall away), `MECHANICAL.md` (Rows, Input module, Rear connectors), invariant 2 and the ground-lift text of `CHAIN.md` (SW901 leaves the input row board), decision 163's two ribbons, the XLR board of 244, the cheeks model. Until then the cable table of `INPUT-MODULE.md` still shows the two-socket cable from before decision 246.
- **Direct output beside the input pins on J1** (channel `STATUS.md`, For /system): pins 1 and 3, and 10 and 12, are neighbours in the header with up to +28 dB between them; the flat cable has a ground wire between. **[proposed]**: keep the pinout and rely on the bring-up check at full trim.
- **Production assembly of through-hole parts** (power `STATUS.md`, For /system): decision 133 covers the prototype; decide for production with the channel cards.
- **Converter efficiency** (power board session): `tools/heat_budget.py` assumes 88 %, the brick row 90 %; one reported figure settles both.

## Waiting for the user's confirmation

- **Frame (decision 234):** the oak cheeks' construction (rail pockets, one M5 per rail end; lip figures of decision 251). Concept model with renders and a 3D page: `hardware/mechanical/cheeks/`; open there: the cover's fixing at the tilted rails. Fire safety (235), the rear (240, 242) and the power bay's rear strip (250) are settled.
- **Bottom cover make** (decision 235 fixes only metal and holes at most 3 mm). Claude's proposal **[proposed]**, not recorded as a decision: GAH Alberts Kantoflex perforated aluminium, anodised, Ø2 mm holes at 3.5 mm pitch, 1000 × 200 × 0.8 mm (Bauhaus 1069371, EUR 40.50 on 2026-12-20); the prototype cover (about 315 × 340-360 mm) as two 315 mm pieces from one sheet, overlapped 20-40 mm front to back and joined with 3-4 aluminium pop rivets; stainless screws with large washers through the perforation; a scraped spot under a serrated washer for the bonding wire, each piece checked with a meter. Still open: the front fixing against the rail's 6° tilt (printed V-0 wedges proposed), feet on the cheeks, re-pricing `frame_fixed_eur` (EUR 40). A 16-channel cover needs two sheets and more seams or a cross bar. The outline can be drawn once the rear boards give the rear inside height; a trial pair in MDF can come before.
- **Still [proposed] in the contracts:** legend wording, the logo's place on the power bay strip (207), the regulators under the fader, the beat LED's colour and place (216), the booth and rear legends, the V/OCT trimmer's fixed value for the product.
- **Licensing wording (decision 209).**
- Nothing waits on the channel card, master card or power board decisions made under delegation: 125-128, 139-143, 144, 146-150 and 177 are accepted.

## Cost

Estimate from `tools/costs.py estimate` (2026-12-30, before VAT and shipping): €1,086 / €1,407 / €2,131 for 4 / 8 / 16 channels. The frame set by the user (2026-10-09): the prototype is 4 channel cards, maybe 2; the 16-channel console's cost stays in view for a possible product; the ladder filter stays. Principle: live device, not studio gear (decision 135); E24 values (134); fee-free JLCPCB parts first (137); every off-board part counted (171); one power input only. The 27 hand-soldered chips stay on the first prototype, production machine-places them (decision 190). Reviews: `docs/reviews/` (latest system review 2026-10-21); levers in `docs/ROADMAP.md`, Cost review, and in each board's `STATUS.md` or `CHECKLISTS.md`. Realized costs: the private ledger, `/cost ledger` (decision 136). Not yet in `docs/costs/offboard.csv`: the rear boards' jacks after decision 248 (a `/cost` run once they are drawn).

## Pending outside the boards

- **Jacks (decision 248):** 50 HOOYA PJ-612G (LCSC C48982471) ordered 2026-12-28 (samples, an 8-channel build and spares; the prototype needs 27, or 28 with the PHONES jack trial). No NYS216 sample is needed any more.
- **Fourth Electrokit order,** placed by the user 2026-12-30, delivery pending (`simulation/filter/electrokit-order-4.csv`, 7 lines): two SSI2162, integrator capacitors for test 15, 2.2 nF, two 1 kΩ multiturn trimmers, a 10 kΩ pot. Record its total with `/cost ledger`. The second and third orders are delivered (order files beside it; bench setup in `simulation/BENCH.md`); record the second order's total if it is not in the ledger yet.
- **Faders:** the prototype's Same Sky PTNS2-6015M-B10 from Mouser, channels and master (decisions 253, 255), with countersunk M2 screws; for the product a quote or sample of the TT PS60-1 with a 15 or 17.3 mm lever (decision 252).
- **Panel pots and knobs** from Thonk and Tayda for the prototype, every pot with a threaded bushing and nut (decision 229); Tayda only for C10K, C100K, A500K and the dual B10K: combine orders, and record the duties and fees paid with `/cost ledger`. The BALANCE pot SX-POT-018 (Alpha B100K with centre detent, Thonk): buy spares with the knob samples. An email to Thonk went out 2026-12-19 (pot codes, special values, RoHS and REACH, VAT); update `docs/parts.csv` when the reply comes.
- **RoHS:** the declaration for the AS3046D (master) was requested by email 2026-10-09; without it the part blocks the master's PCB order. Supplier declarations live in git-ignored `docs/rohs/`. Every part needs a `RoHS: <source>` in `docs/parts.csv` when chosen (decision 116).
- **Ground-lift switch:** the GPBS850L button with a tall captive printed cap (decision 254, 2026-12-29); the cap length from a measured PJ-612G, then a print on a real switch; drawn with the master's rear board.
- **Fader cap:** printed in Bambu PETG HF (decision 255; `hardware/mechanical/fader-cap/`); waiting on a test print of the fit coupon on a delivered fader, and, before the panel order, the measured travel of the delivered faders (the 3.0 × 66 mm slot has about 0.4 mm free per end) and a slot and countersink trial in FR4 (channel `CHECKLISTS.md`).
- **Filament RoHS (decision 255):** no statement found for Prusament PETG V0 (bezels, brackets) or Bambu PETG Translucent (button cap windows): ask the makers before printing parts for the build (`docs/parts.csv`, SX-MECH-009, 010).
- **CE (EU) and FCC (USA) compliance** before any sale: outline in the `ROADMAP.md` backlog (not decided). The user: no emails or quote requests to EMC labs until the full build is ready.
- **User documentation** (none yet): it must carry the warning of decision 224, that the 10-pin power ribbon inside the unit is not a Eurorack power connector (other pinout, ±20 V).
- **Commercialization (decision 209, wording [proposed]):** an IP lawyer's review of the trademark section of `LICENSE.md` and the Contributor Agreement before the first sale, with the GPL-3.0 commits from before decision 70; the private business repository named in `CLAUDE.md` rule 10 before the first real quote or price arrives; EU trademark registration is the user's call.
- **Backlog** (mains power, cost-cut and power-cut candidates): `docs/ROADMAP.md`.

## How the user likes to work

- Commit and push only when asked; pause for review before each commit.
- "Commit & push" means Claude puts the commit on `main` on origin itself; from a background worktree: `git push origin HEAD:main` (fast-forward only, rebase first if main moved, never force; allowed by the rule in `.claude/settings.json`). The user does not merge or push by hand.
- Give a recommendation with alternatives; one topic at a time; tight budget (flag cost-cut candidates).
- Mark proposals as proposed until confirmed; ask before changing a confirmed decision.
