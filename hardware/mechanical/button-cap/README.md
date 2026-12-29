# Button cap and light shroud (example)

An example of the printed cap for the GPBS850L buttons (decision 75) with the light walls it needs. **Not a settled design**: it shows what fits the numbers in `docs/MECHANICAL.md` and what does not.

Rebuild everything in this folder:

```
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd button_cap.py
```

Every dimension is a named parameter at the top of `button_cap.py`, marked FACT (datasheet or project document), ASSUMED (measure a sample) or DESIGN (free to change).

## Parts

| File | What | Print |
|---|---|---|
| `cap-one-piece.step/.stl` | hollow 8 × 8 × 4 mm cap, 1.2 mm lit face, socket for the 2 × 3 mm plunger tip | one translucent material, face on the bed |
| `cap-two-material.step` (or the `-body` and `-window` STLs) | the same cap split in two: opaque walls and border, translucent 6 × 6 mm window with the socket post | two materials from the AMS, face on the bed |
| `shroud.step/.stl` | fixed light wall: a ring around the switch body and a channel over the LED with a 45° reflector and a roof | opaque white, roof on the bed |
| `cap-rear.step/.stl` | tall cap for the rear ground-lift button SW901 (decision 254): 8 × 8 × 17.1 mm, solid above the socket, 10 mm flange that keeps it captive behind the rear piece | one opaque material, socket mouth on the bed, no support |
| `fit-coupon.step/.stl` | five caps with the socket 0.00 to 0.20 mm oversize per side; the pointed end is the tightest | to find the press fit on a real switch |
| `button-cap.3mf` | Bambu Studio project (P1S, 0.4 mm nozzle, 0.20 mm layers): two-material cap, shroud and fit coupon on one plate with their filaments assigned (1 PETG Translucent, 2 black PETG HF, 3 white PETG HF); written by `python3 make_3mf.py` from the STL files | open in Bambu Studio |
| `button-cap.FCStd` | the assembly with the switch, LED, board and panel as reference solids | open in FreeCAD |
| `section.svg` | cut through the plunger and the LED: released, latched, full press | |
| `section-rear.svg` | the rear cap on the upright rear board: released (bonded), latched (LIFT), full press | |
| `checks.txt` | collision checks and smallest gaps over the travel | |

## Why the light channel is not on the cap

The switch body is 8.5 mm square and its top is 8.5 mm above the board; the panel underside is at 10.0 mm and the plunger travels 2.5 mm. The cap is 8 mm square (decision 195), so it is narrower than the body, and anything hanging from it under the panel would hit the body top before the travel ends. A leg or skirt on the cap cannot reach down to the LED beside the switch. The light therefore comes up a fixed channel, passes through the gap of about 1 mm between the body top and the channel roof, and enters the hollow cap from below.

## Rear cap (ground-lift button, decision 254)

The same switch stands on the master's upright rear board, about 24.2 mm behind the rear piece (decision 248, `REAR_PCB_TO_PANEL`: set it from a measured PJ-612G). The cap is the top-panel cap from the socket down and solid above it, with no LED. Its face stands 2.5 mm above the rear piece released, 1.0 mm latched and flush at full press. A flange 0.3 mm behind the rear piece keeps it from being pulled out through the 8.4 mm hole, so it goes on the switch before the rear piece is fitted. It is not in `button-cap.3mf`.

## Not verified

- The rear cap: its fit on the tip (same socket as the coupon, in a solid wall) and its free return in the hole over 17 mm, on a printed cap and a real switch.

- Height of the 2 × 3 mm plunger tip (not dimensioned on the drawing; 3.3 mm assumed). The socket is 2.8 mm deep.
- The press fit: print the coupon.
- Brightness and evenness: only a print over a lit LED shows them. The path is indirect, so expect to raise the LED current.
- The shroud's outline against the board: in the placement of 2026-12-05 other parts stand inside it at six of the eight buttons.
