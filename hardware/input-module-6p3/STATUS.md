# Input module status

Updated 2026-12-22 (/system via handoff: decision 240, third rear rail, 84 mm inside at the rear, rear strip at 90° to the top panels; the module stands between the two rear rails, 41.7 mm clear). 2026-12-10 (/system: power ribbon 10-way, decision 224: no board change; the dry fit in `CHECKLISTS.md` now uses a 2×5 power socket, which must not mate with J3). 2026-12-05 (/system: channel J1 moved 3 mm forward, decision 214). 2026-12-04 (/system esd, decision 210: the module stays passive, no clamps; the channel card clamps at J1; at layout, the jack sleeves to a solid AGND pour joined to the header's AGND pins 2, 5-8 and 11 by the shortest path). 2026-12-02 (/system: channel J1 position, decision 205; cable reach to check at layout). 2026-10-19 (schematic: input header J3 redrawn as the 2x6 box header of decision 181). 2026-10-18 (/system input-cable: header, cable and pinout, decision 181; /cost: IDC flat cable, decision 180). 2026-10-17 (/system: ready-made input cable, decision 179). 2026-10-13 (/system: exhaust slots in the rear strip, decision 167). 2026-10-11 (/system mechanical: decision 160).

- Schematic done, ERC 0/0; the Rean NYS216 jacks J1, J2 stay (decision 132).
- J3 (2026-10-19, decision 181): Adam Tech BHR-12-VUA 2x6 box header (SX-CONN-024) on the stock KiCad parts of the channel card's J1 (`Conn_02x06_Odd_Even`, `IDC-Header_2x06_P2.54mm_Vertical`; the user's choice), pinout as `docs/INPUT-MODULE.md` checked pin by pin in the netlist, DO_L/DO_R no-connect; footprint check in `CHECKLISTS.md`. Estimate €811 / €1,072 / €1,684 at 4 / 8 / 16 channels (was €812 / €1,073 / €1,687).
- Header and cable settled (decision 181, `docs/INPUT-MODULE.md`): Adam Tech BHR-12-VUA 2x6 box header (SX-CONN-024), no latches; cable Würth WR-CAB 12-way (SX-WIRE-006) with two Adam Tech FCS-12-SG sockets (SX-CONN-025), 150 mm, 1:1. Pinout 1 DO_L, 2 AGND, 3 L+, 4 L−, 5-8 AGND, 9 R+, 10 R−, 11 AGND, 12 DO_R (misplug-safe against a 2x4 power socket).
- Cost (2026-10-18): estimate in `CHECKLISTS.md`, Cost-cut levers; the header saving is counted since J3 is on SX-CONN-024 (2026-10-19).
- PCB: not started. Layout per decision 160 (`docs/MECHANICAL.md`, Rear and input module); checks in `CHECKLISTS.md`.

## Next

1. PCB after the channel card PCB (`docs/CONTINUE-FROM-HERE.md`); J3 placed facing forward (`CHECKLISTS.md`).
- REACH (decision 213, invariant 11): when this board's BOM is fixed, every part gets `REACH: <source, Candidate List date, SVHC none | substance>` in `docs/parts.csv` next to `RoHS:`. An SVHC does not block a part; it is recorded. First maker survey: `docs/reviews/2026-12-05-reach-audit.md`.

## For /system

- At layout: report the module's height against the 41.7 mm between the rear rails (decision 240) and whether the module PCB clears the exhaust slot at 26.3-28.3 mm (decision 167); with the measured NYS216 height.
- 2026-12-05 (decision 214, refining 205): the channel card's J1 sits underneath, along the card, centre 39 mm in front of the card's rear edge (d 279.0, u 16.5). At layout place J3 so the 150 mm flat cable reaches it with a quarter twist (about 40-60 mm span estimated) and report the reach to /system.
