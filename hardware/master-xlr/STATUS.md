# Master XLR board status

Updated 2026-12-28 (/system via handoff: decision 248, see Next 0; before, the same day, `/board master`: project drawn, decision 244).

- Schematic done: 5 nets match the reference, ERC 0/0.
- PCB done: 54 x 31 mm, 2 layers, AGND pour on both sides, tracks 1.0 mm (hot, cold) and 1.5 mm (AGND). DRC: 0 errors, 0 unconnected, 0 parity issues, 10 silkscreen warnings (the XLR outline over holes on the front). Reviewed by the user 2026-12-28.
- No assembly: the user solders the leads, then the XLRs. No sample order (the user, 2026-12-28).

## Fit, from the cheeks model (NYS216 row boards still assumed; superseded if decision 248's upright rear board is confirmed)

Measured from the XLR axis: top edge 16 mm (the booth row board's solder side about 18 mm), bottom edge 15 mm (bottom rear rail about 23 mm), side edges 13 mm outside each axis (3.5 mm from the end of the rear piece). The board sits about 24 mm behind the rear piece.

## Next

0. **Decision 248 (2026-12-28):** the rear jacks are now the vertical HOOYA PJ-612G, whose board sits about 24.2 mm behind the rear piece, the NC3MAV's 24.0 mm. **[proposed]**: the two XLRs move onto one upright rear board with the jacks and this board is not ordered. Do not order it until the user has decided (`hardware/master/STATUS.md`).

1. Only if this board is kept: recheck the 18 mm above the axis against whatever carries the booth jacks (PJ-612G, decision 248).
2. Order with the other boards: lead-free finish, 1.6 mm.
3. At the BOM freeze: choose the two cable ties (at most 2.5 mm wide) and give them and the screws their REACH entries (invariant 11).
4. Checks when the parts arrive: `hardware/master/CHECKLISTS.md`, Main output headers.
