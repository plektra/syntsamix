# Master card

KiCad project `master.kicad_pro`: compressor, master section, outputs. Decisions: `docs/decisions/master-card.md` and `master-card-sheets.md` (and `system.md` for the chain). Shared workflow: `hardware/CLAUDE.md`. Status: `STATUS.md`.

## Sheets and reference prefixes

| Sheet | Scripts | References | Power prefix |
|---|---|---|---|
| Bus summing | `bus_*` | 1xx | 1 |
| AUX return 1 / 2 | `aux_return_*` | 2xx / 3xx | 2 / 3 |
| Compressor | `compressor_*` | 4xx | 4 |
| Sidechain and ducking | `sidechain_*` | 5xx | 5 |
| AUX sends, booth output (66x, decision 245) | `aux_sends_*` | 6xx | 6 |
| Master out | `master_out_*` | 701-750 | 7 |
| Headphones | `headphones_*` | 751+ | 0 |
| Master meter | `meter_*` | 8xx | 8 |
| Power | `power_*` | 9xx | 9 |

Power prefixes 0-9 are all used. References stay three digits.

## Working knowledge

- `scripts/rebuild_all.sh` regenerates every sheet with new UUIDs. After rebuilding for one sheet, restore the unchanged sheets and the root with `git checkout -- <files>`, then rerun `check_netlist.py` and ERC, so commits stay focused.
- New sheet: `sch_create_sheet` through `mcpcall.py` (see `build/calls_*_sheet.json`), add `<name>:<power prefix>` to `SHEETS` in `rebuild_all.sh`, write `reference/<name>_title.json`.
- Root sheet pins nobody uses: list them in `scripts/reference/root_nc.json`; `root_links.py` puts no-connect markers on them.
- Shared scripts (`check_netlist.py`, `mcpcall.py`, `post_wired.py`, `fix_paths.py`, `root_links.py`, `schlayout.py`, `make_reference.py`) are symlinks to `hardware/channel-card/scripts/`.
- `"clean_justify": true` in a sheet's title file stops `post_wired.py` from leaving the text of vertical resistors on their bodies; `field_at` moves single texts.
- Panel draft: `scripts/panel_draft.py`, drawn by `hardware/channel-card/scripts/panel_render.py`; its AUX band follows the channel strips' section lines.
- Power budget: `scripts/power_budget.py [raw volts]` (decision 95). LM317/LM337 (onsemi LM317TG/LM337TG) sit on Wakefield 637-10ABPE heatsinks (12.67 °C/W, decision 174); the limit is the parts' 125 °C junction rating at decision 167's 57 °C inside air (LM317 about 111 °C worst case; the script prints the heatsink each case needs for 100 °C); the heatsinks are live (LM317 tab = +15 V, LM337 tab = raw −20 V), so keep them apart or insulate them.
- Simulations behind the compressor and sidechain: `simulation/compressor/`, `simulation/sidechain/`. The shared op-amp model's 0.69 mA limit is its slew current; the output is a 50 Ω source, so it drives low-ohm loads like SC_ENV's 1.7 kΩ.
- A divider or pot wiper feeding an inverter (THRESHOLD, R516) is loaded by the inverter's input resistor: include it when computing the range (decision 199: 1.83 V, not 2.0 V).
- Never hang a resistor (inverter input, divider) on a hold capacitor (C504 in the ducker, the compressor's peak hold): it adds a discharge path and shortens the release. Get the polarity upstream instead (decision 104).
- After `rebuild_all.sh`, restoring the root `master.kicad_sch` from git is safe: the sheet instance paths still resolve (checked with a netlist export, 2026-10-08).
- Raw rails reach the Master out sheet as hierarchical labels from the Power sheet (+20V_RAW, −20V_RAW, decision 128); a new root sheet pin is added by hand in `master.kicad_sch` (copy an existing `(pin ...)` block on a free 2.54 mm slot of the sheet edge), then `root_links.py` (run by `rebuild_all.sh`) labels it.
- Rear jacks are off the card (decision 163): the ribbon headers J603 (AUX sends sheet) and J903 (Power sheet) reach the other sheets through root sheet pins (RETn_L+/L-/R+/R-, EXT_T, EXT_SEL). The pins were added by a script, not by hand: on a free 2.54 mm slot, then `root_links.py` labels them. The main outputs leave on J701/J702 on the Master out sheet (decision 244).
- Hand-soldered SMD parts carry the symbol field Assembly = "hand (decision 150)" (DG413, SSI2162, DRV135UA, AS3046D on the master); `tools/costs.py` treats them as user-soldered per symbol. Keep the field on any new symbol of these types.
- Beat LED (decision 221, `simulation/beat/`): a detector with a fixed hysteresis behind a rectifier must be checked at the hottest level with one bass note alone, not only with the beating pair: the ripple grows with the level. A capacitor across a precision rectifier's feedback resistor adds a filter pole without an op amp.
- Op amp type per reference: `LOWP` in `compressor_wired.py` and `meter_wired.py` lists the TL062 positions (decision 126); add references there, including the temporary multi-unit names (`U9<ref><unit>`). `JFET` in `bus_wired.py` lists the bus TL072 (U106, decision 173); NE5532 is kept only where noise gain or drive needs it (bus summers U101-U105, send drivers U601/U621, master out I-V U702).

## Component values and parts (decisions 134, 137)

This board owns its value selection. Choose every resistor and capacitor value from the E24 series (capacitors preferably E12 or E6). Keep a value outside E24 only where the circuit needs a ratio or accuracy that E24 values cannot give, singly or as a pair of E24 parts, and list it with its references and reason in `CHECKLISTS.md`, "Component values". Review that list before layout and after any value change. Each value outside the JLCPCB basic library costs a $3 fee per type per order.

Parts (decision 137): for every SMD part JLCPCB places, take a JLCPCB basic part first, then a "preferred" part (no fee), then another LCSC extended part, and a part LCSC does not stock only as a last resort. Another maker's basic part with the same function is fine once its datasheet confirms pinout, package and limits. Record each part that still costs a fee, with its reason, in `CHECKLISTS.md`; `python3 tools/costs.py extended` lists them.
