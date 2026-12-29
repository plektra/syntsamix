# Channel card

KiCad project `channel-card.kicad_pro`: one stereo channel. Decisions: `docs/decisions/channel-card.md`, `channel-card-filter.md` and `channel-card-parts.md` (and `chain.md` for the chain, `system.md` for cross-board functions, `panel.md` for the panel). Shared workflow: `hardware/CLAUDE.md`. Status: `STATUS.md`.

- Sheets: Input, Filter, Level, Routing, Meter, Chain and power, HPF (decision 217; the Filter sheet hands it L/R_FAC, L/R_FILT, FCV, QW and QLIM and takes the selected wet signal back as L/R_FSEL; its SSI2162s use the `SSI2162_SUM` symbol, whose current outputs are passive so two cells can share one virtual earth). Generators and the full rebuild how-to: `scripts/README.md`; rebuild and check everything with `scripts/rebuild_all.sh`.
- `rebuild_all.sh` regenerates every sheet with new UUIDs: restore the unchanged sheets and the root (`git checkout -- <files>`), then rerun `check_netlist.py` and ERC, so commits stay focused (as on the master).
- The shared sheet tools live in `scripts/` here; the master card symlinks to them, so a change here affects both projects. Rerun both projects' checks after editing one.
- Filter facts (SSI2144 Rev 3.0) are in `docs/SPEC.md` section 3; the simulation behind the gain structure is in `simulation/filter/`.
- Layout cautions: keep each SSI2144's offset trim and tempco resistor close to the chip; 8 filter cores need significant board area.
- PCB placement: `scripts/placement.csv` holds every part's position; `scripts/placement.py` (KiCad's Python) checks it, writes the board file (`--apply`, KiCad closed) and reads hand moves back (`--pull`). `--seed` restarts it from `floorplan.py --twosided` and drops hand moves. Layout rules that place a part next to a pad live in `floorplan.py`'s `NEAR`.
- PCB routing is a build, by the method of the ESP32-PDM pdm-4ch board: `scripts/pcbroute_rules.py` (rules, layer order, the L4 comb, fixed copper) → `pf_export.py` → `fr_route.py` (Freerouting, up to two hours) → `pcbroute_build.py` → `stitch_tabs.py` (heat vias) → `pcbroute_build.py` (zones filled, DRC, `--land` only when clean). How-to in `scripts/README.md`, "PCB routing". The board file is the output: change the rules or the placement, never the copper by hand. `routing_build.py` and `routing_wired.py` are the schematic's Routing sheet, not this. The silkscreen is `scripts/silk.py` (rerun after `placement.py --apply`) and the stackup in the board setup `scripts/stackup.py`. New parts go onto the routed board without a new routing run (`placement.py --add`, `pf_one.py`, `fr_route.py --add`: README, "New parts on the routed board").
- A value or part change with the same footprint needs no placement or routing run: rebuild the sheets, then change the footprint's `Value`, `ProjectPN`, `MPN` and `SupplierPN` properties in the board file as text (KiCad closed) and run DRC with schematic parity (decision 249).
- Seeds and keep-outs in `floorplan.py` (re-placement of 2026-12-19): `IC_LATE` seeds the HPF block underneath beside the audio header, the back-to-back coupling can pairs and the chips that moved underneath (the trial script `hpf_trial.py` is retired); `NEAR_FIRST` places the regulators' capacitors before anything else; `shrouds()` keeps the light shroud's outline free on the top side around every button and its LED until the lighting option is chosen (`placement.py` checks it; the two stacked button pairs share a wall, listed in its `ACCEPTED`).
- PCB trial and panel drawing: `scripts/floorplan.py` (KiCad's Python; `--twosided` is the chosen route, decision 194) and `scripts/panel_render.py` (panels and underside view, `scripts/build/panel.html`; it also draws the master's `panel_draft.py`). The control positions live in both scripts' `ROW`: change them together and rerun both.
- Panel stack: top-side parts at most 9 mm under the panel (decision 107); trimmers and jumper headers go on the underside, adjustable through the bottom cover (decision 112); one audio and one power chain header on the underside, on the multi-drop chain cables, pin 1 toward the front (decisions 109, 175). Chosen parts and open checks: `STATUS.md`.

## Filter

24 dB/oct (4-pole) ladder LPF, resonance on the LPF only. Not required to be Moog-style.
- Baseline: Sound Semiconductor SSI2144 (SSM2044 reissue). Datasheet Rev 3.0 facts are recorded in `docs/SPEC.md` section 3
- Fallback: AS3320 / V3320 (CEM3320 clone)
- Gain structure: "hot" drive at the datasheet nominal level by default, a prototype jumper for medium drive, per-channel bypass, half resonance compensation through the datasheet's LM13700 Q VCA (jumper: none/half/full). Simulation in `simulation/filter/`
- Sold by synth-DIY resellers (Electrokit, Thonk), not by Mouser or DigiKey.

## Component values and parts (decisions 134, 137)

This board owns its value selection. Choose every resistor and capacitor value from the E24 series (capacitors preferably E12 or E6). Keep a value outside E24 only where the circuit needs a ratio or accuracy that E24 values cannot give, singly or as a pair of E24 parts, and list it with its references and reason in `CHECKLISTS.md`, "Component values". Review that list before layout and after any value change. Each value outside the JLCPCB basic library costs a $3 fee per type per order.

Parts (decision 137): for every SMD part JLCPCB places, take a JLCPCB basic part first, then a "preferred" part (no fee), then another LCSC extended part, and a part LCSC does not stock only as a last resort. Another maker's basic part with the same function is fine once its datasheet confirms pinout, package and limits. Record each part that still costs a fee, with its reason, in `CHECKLISTS.md`; `python3 tools/costs.py extended` lists them.
