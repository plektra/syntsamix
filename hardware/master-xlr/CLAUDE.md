# Master XLR board

KiCad project `master-xlr.kicad_pro`: the small passive board behind the master's rear piece that carries the two main output XLRs (Neutrik NC3MAV). Decision 244 (`docs/decisions/master-card.md`); it belongs to the master card, so work on it in `/board master` sessions. Shared workflow: `hardware/CLAUDE.md`. Status: `STATUS.md`.

- `scripts/rebuild_all.sh` (KiCad closed) redraws the schematic, checks it against `xlr_build.py`, runs ERC, builds the PCB (`pcb_build.py`) and runs DRC with parity. Edits made by hand in KiCad are lost: put them into the scripts.
- J1/J2 are the XLRs, J3/J4 the wire pads for the leads from J701/J702 on the master card. Pad n = XLR pin n: 1 AGND, 2 hot, 3 cold. The G contact joins pin 1 here and never the frame.
- The front is the component side and faces the rear piece, drawn as seen from behind the mixer (left at the left). `pcb_build.py` asserts the hole pattern against Neutrik's drawing ST-NC3MAV index C; symbol and footprint are KiCad's own.
- The leads enter from the back, under a cable tie through the two 3.2 mm holes. Their joints lie under the XLR bodies, which end 7.8 mm above the board: solder the leads before the XLRs.
- DRC: `pth_inside_courtyard` and `npth_inside_courtyard` are ignored for that reason (the courtyard is the XLR's flange outline). The remaining `silk_over_copper` warnings are that outline crossing holes.
