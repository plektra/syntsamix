# CLAUDE.md

Project context for Claude Code. Read this first, then:

1. `docs/CONTINUE-FROM-HERE.md`: project-level handoff (which board is where, what is next)
2. `docs/decisions/INDEX.md`: every decision with its status and area file
3. `docs/ARCHITECTURE.md`: system diagram, cross-board budgets, chain lines, invariants (the constitution; changed only in `/system` sessions)
4. For the work at hand: the board's `CLAUDE.md` and `STATUS.md` (`hardware/<board>/`), its decision file in `docs/decisions/` (short current rulings; full text in `docs/decisions/record/` only when needed, decision 154), and `hardware/CLAUDE.md` for the shared schematic workflow

Read the rest only when the task needs it: `docs/SPEC.md` (full specification), `docs/CHAIN.md`, `docs/INPUT-MODULE.md` and `docs/MECHANICAL.md` (interfaces between boards), `docs/PART-NUMBERING.md`, `docs/ROADMAP.md` (phases, backlog), `simulation/CLAUDE.md`.

For the user: `docs/WORKING-WITH-CLAUDE.md` describes the roles and the session loop: `/board <board> [phase]` for board work, `/system [topic]` for architecture, `/handoff` to wrap up, `/progress [board]` for a compact progress overview and what to do next, `/validate <scope>` for an independent check, `/cost <scope>` for a cost review and `/cost ledger` for realized costs (the `architect`, `validator` and `cost-controller` sub-agents and the helpers `part-facts`, `build-check`, `sim-run` and `stock-check` live in `.claude/agents/`, each on a set model: decision 151). Work one board and phase per session (for example "power board schematic"), and update that board's `STATUS.md` before ending. Use sub-agents only for bounded jobs with a short result, through those helpers (datasheet fact checks, build-and-check loops, simulation runs, stock checks), never a general-purpose agent, which would run on Opus; design choices stay in the main conversation with the user.

## Project

A modular, analog pro audio mixer for connecting synthesizers and instruments in electronic music live performances. Designed in KiCad. The specification is complete (v0.7); all schematics are drawn (the channel HPF of decision 217 on 2026-12-10, its values still proposed), the channel BALANCE control of decision 227 on 2026-12-19; PCB layout is next.

## Prototype scope (confirmed by the user)

- 4 stereo channels
- Per channel: balanced inputs, level fader, balance (decision 227, replacing 22: cut only, through the VCA; drawn 2026-12-19), mute, switchable 100 Hz low-cut, soft-clipping input stage, 24 dB/oct ladder LPF with resonance and bypass, 2 AUX sends and returns (stereo by default, mono-capable), main/compressor bus assign
- Sidechain ducking: per-channel DUCK button applies the master's sidechain envelope to the channel VCA
- Compressor on a dedicated compressor bus, with selectable/routable sidechain input; the sidechain has an LPF (main intent is bass pumping)
- PFL per channel (post-filter, pre-fader, pre-mute); headphones switch to the cue bus automatically while any PFL is active
- 8-segment LED level meter per channel (post-filter, pre-fader)
- Master: headphone output, stereo LED meter on the master bus, beat LED on the cue bus as a tuning aid (decision 216)
- Modular by design: channel strips can be added one at a time; no channel card depends on another
- Inputs accept hot Eurorack levels (up to ±12 V peak) as well as line levels
- Channel HPF (decision 217, replacing 8): a 12 dB/oct high-pass beside the ladder, sharing cutoff, resonance and CV, with an HPF button in front of BYPASS in the left column and RESONANCE on the right (decision 222); its resonance follows the ladder's, self-oscillation included (decision 220); it is drawn on its own sheet (2026-12-10) and in the budgets; its circuit values are still **[proposed]** until breadboard test 15. The fixed switchable 100 Hz low-cut stays
- Input jacks sit on a separate passive input module (12-pin IDC header, `docs/INPUT-MODULE.md`); the cutoff CV IN and CV OUT jacks are on the channel card's top panel (CV OUT chains the cutoff to other channels; a CV AMT attenuator sets the depth and a +KNOB button selects CV only or CV + pot, decisions 165 and 197)
- Stereo button functions switch through DG413 analog switches (CD4052B at virtual-earth bus ends: bus assign, PFL, SC send, decision 183); audio never runs through a button: buttons carry logic, LED and DC control currents (MUTE and DUCK switch the VCA control voltage directly, +KNOB changes the cutoff knob's path over; decisions 142, 152 and 198)

## How to work on this project

1. **Separate confirmed from assumed.** `docs/decisions/` records what the user confirmed; text marked **[proposed]** is only proposed. Never treat a proposal as settled. Ask before changing a confirmed decision.
2. **Spec first.** Settle the open items in `docs/decisions/INDEX.md` before drawing schematics. New decisions take the next free number, go into their area file as a short ruling and into `docs/decisions/record/` in full, and get a row in the index (decision 154; check with `tools/check_decisions.py`).
3. **Simulate before layout.** Prove the filter gain structure (headroom and noise) in ngspice or on a breadboard before committing the channel card design.
4. **Use the KiCad MCP server** for schematic and PCB edits. Pause for the user's review before each commit. Run ERC after schematic changes and DRC after layout changes.
5. **Keep modules independent.** Each module is its own KiCad project or hierarchical sheet with a documented chain interface (audio and power ribbon pinouts).
6. **Number every part.** Give each placed symbol the BOM fields in `docs/PART-NUMBERING.md` and register new part types in `docs/parts.csv`.
7. **Keep licensing tidy.** New code files get the two-line SPDX header (`PolyForm-Noncommercial-1.0.0`); other new paths must be covered by `REUSE.toml`. Run `reuse lint` before committing.
8. **Keep the cost down (decision 135).** This is a live performance device, not studio equipment: accuracy that the audience cannot hear may be traded for cost; reliability, headroom, click-free switching, a stage-quiet noise floor, the ladder filter, safety and RoHS may not. Values come from E24 (decision 134); SMD parts come from the JLCPCB basic or preferred library wherever one fits (decision 137). Estimates come from `tools/costs.py`; realized costs go in its private ledger (decision 136).
9. **Check part facts.** Do not invent pinouts, footprints or electrical limits. Look them up in datasheets, and say so when you cannot verify something. Every part must be RoHS compliant, with its source recorded in `docs/parts.csv` (invariant 9, decisions 116 and 122). REACH is record and declare, not a veto: each part's `REACH:` source and SVHC status go in `docs/parts.csv` when the BOM is fixed (invariant 11, decision 213).
10. **Keep business material out of this repo.** This repository is public. Retail prices, margins, sales plans, quotes from suppliers, manufacturers and test labs, negotiated terms, formal test reports from labs (EMC and others), the compliance technical file, customer and dealer details and business plans go only in the private business repository, never here: not in a commit, a decision record, a review or a STATUS file. Published material such as a Declaration of Conformity may come here, and so may engineering work: home pre-compliance measurements, bench results and the fixes they lead to (`hardware/power/CHECKLISTS.md`). When unsure, ask the user before committing. Costs estimated from public prices (`tools/costs.py`, `docs/costs/prices.csv`) stay here; realized costs stay in the git-ignored ledger (decision 136).

## Repo layout

```
README.md        landing page (project, features, status)
CLAUDE.md
.claude/commands/  /board, /system, /handoff, /validate, /cost, /progress
.claude/agents/    architect (contract reviewer), validator (independent design checks), cost-controller (cost reviews); helpers part-facts, build-check, sim-run, stock-check
LICENSE.md, REUSE.toml, LICENSES/  licensing (decision 70)
docs/            CONTINUE-FROM-HERE.md, ARCHITECTURE.md, WORKING-WITH-CLAUDE.md, SPEC.md, CHAIN.md, INPUT-MODULE.md, MECHANICAL.md, PART-NUMBERING.md, parts.csv, ROADMAP.md
  decisions/     decision log by area (short current rulings), INDEX.md (DECISIONS.md is a pointer to it)
    record/      full text of every decision
  reviews/       validator and cost-controller reports
  costs/         prices.csv, overheads.csv (inputs of tools/costs.py); ledger.csv of realized costs is private (git-ignored)
hardware/        CLAUDE.md: shared schematic workflow; each board has CLAUDE.md and STATUS.md
  channel-card/  KiCad project (stereo channel)
  input-module-6p3/  KiCad project (6.3 mm input module)
  libs/          shared symbols (syntsamix.kicad_sym) and footprints
  master/        KiCad project (compressor, master, outputs)
  mechanical/    printed parts as FreeCAD scripts with their outputs (button cap example)
  power/         KiCad project (24 V brick input, non-isolated converters to ±20 V; decisions 81, 100)
simulation/      ngspice model, filter results, breadboard plan, BOM and order files
```

## Current status

<<<<<<< HEAD
Spec v0.7 complete (decisions 1-233; RoHS is invariant 9, REACH invariant 11). Schematics done for the input module, channel card, master card and power board (ERC 0/0); the power board PCB is done (2026-10-20, built by scripts, decision 186) and rebuilt 2026-12-12 with its two power headers as 2×5 (10-way power ribbon, decision 224; waiting for review; the master's header drawn 2026-12-12 with its ESD parts, decision 226); the channel card PCB is placed (2026-12-05, by scripts, waiting for review) and is fully routed by scripts (2026-12-08, the ESP32-PDM board's method; plane plan decision 215, critical nets fixed first; layout checks open, waiting for review; the channel HPF of decision 217 is not in it: its floorplan trial of 2026-12-10 fits the block underneath in front of the filter; its schematic was drawn 2026-12-10 and its panel row settled by decision 222; the re-placement and a rerun of the routing build follow, with the 2×5 power header of decision 224) as one board with SMD parts on both sides (decision 194; contract texts decisions 201-203; panel and header values decision 205, J1 decision 214); the other PCBs follow. Per-board detail is in each `STATUS.md`; the order of work is in `docs/CONTINUE-FROM-HERE.md`.
=======
Spec v0.7 complete (decisions 1-232; RoHS is invariant 9, REACH invariant 11). Schematics done for the input module, channel card, master card and power board (ERC 0/0); the power board PCB is done (2026-10-20, built by scripts, decision 186) and rebuilt 2026-12-12 with its two power headers as 2×5 (10-way power ribbon, decision 224; waiting for review; the master's header drawn 2026-12-12 with its ESD parts, decision 226); the channel card PCB is placed (2026-12-05, by scripts, waiting for review) and is fully routed by scripts (2026-12-08, the ESP32-PDM board's method; plane plan decision 215, critical nets fixed first; layout checks open, waiting for review; the channel HPF of decision 217 is not in it: its floorplan trial of 2026-12-10 fits the block underneath in front of the filter; its schematic was drawn 2026-12-10 and its panel row settled by decision 222; the re-placement and a rerun of the routing build follow, with the 2×5 power header of decision 224) as one board with SMD parts on both sides (decision 194; contract texts decisions 201-203; panel and header values decision 205, J1 decision 214); the other PCBs follow. Per-board detail is in each `STATUS.md`; the order of work is in `docs/CONTINUE-FROM-HERE.md`.
>>>>>>> origin/main
