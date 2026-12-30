# Printed fader cap

A small cap for the 60 mm faders that stays clear of the panel (decision 255; replaces the Sifam Sleek proposed in decision 208). **Not test-printed yet**: print the fit coupon first.

Rebuild everything in this folder:

```
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd fader_cap.py
```

Every dimension is a named parameter at the top of `fader_cap.py`, marked FACT (datasheet or project document), ASSUMED (measure a sample) or DESIGN (free to change).

## Why print it

The fader's lever (Same Sky PTNS2-6015M-B10, decision 253) ends 9.9 mm above the panel and is 4 × 1.2 mm over its top 10 mm. A bought cap goes down the lever until something stops it:

| Cap | Slot depth | On this lever |
|---|---|---|
| Sifam Sleek (drawing 05/LK080 issue 03) | 10.0 to 10.8 mm | sits level with the panel and rubs |
| Sifam Micro Soft (drawing 3/LK 070 03) | about 6.0 mm | stands 3.9 mm above the panel (rejected by the user: too high, and the look) |
| this cap | 8.7 mm | the lever's tip stops in the slot's ceiling, the cap floats 1.2 mm above the panel |

## The cap

8.0 mm across the card, 11.0 mm along the travel, 10.7 mm tall, the two finger faces hollowed above a 2.5 mm band, top 7 mm long with a line across it. Solid, with the slot as its only opening: 8.7 mm of grip on the lever, walls of 3.3 mm or more around the slot. Its top is 11.9 mm above the panel (the Sleek's: 12 mm). The gap to the panel is `GAP`; the slot depth follows from it. At both ends of the travel the cap passes over the fader's two screws, so these are countersunk M2, flush with the panel; the panel slot is 3.0 × 66 mm: 0.9 mm free per side of the 1.2 mm lever, and long enough for the lever's 5 mm width where it passes the panel (decision 255).

## Parts

| File | What | Print |
|---|---|---|
| `cap-one-piece.step/.stl` | the cap with the line as part of it | one material, underside on the bed, no supports (the slot's ceiling is a 1.3 mm bridge) |
| `cap-two-material.step` (or the `-body` and `-line` STLs) | the same cap split in two: body, and the line as a 1.2 × 0.6 mm inlay across the top | two materials from the AMS, underside on the bed |
| `fit-coupon.step/.stl` | five caps with the slot 0.00 to 0.20 mm oversize per side across the lever's thickness; the pointed end is the tightest | to find the press fit on a real lever |
| `fader-cap.FCStd` | the assembly with the fader body, lever, board and panel as reference solids | open in FreeCAD |
| `section.svg` | cuts along the travel and across the card | |
| `checks.txt` | gaps, walls, grip and collisions at the travel's centre and both ends | |

## Not verified

- The press fit (`FIT_T`, 0.05 mm per side as drawn): print the coupon, try each cap on a delivered fader, put the best value in `FIT_T` and rebuild. The cap must go fully home by hand and not come off when the fader is thrown.
- The lever's dimensions are from the maker's drawing; measure one on delivery (thickness, width, and the 9.9 mm above the panel on an assembled strip).
- Filament and colours are settled by decision 255: Bambu PETG HF (`SX-MECH-008`), grey on the channels, white on the master; the line's colour is the user's to choose. The cap is under decision 235's 1750 mm³ limit, so it needs no V-0 filament.
- The slot's end clearance (about 0.4 mm) on a delivered fader, and the 0.6 mm of FR4 between countersink and slot on a test piece.
- The master's fader RV701 is the same part on the prototype (decision 255); for a 17.3 mm lever set `LEVER_L` and the slot deepens with it up to the tang's 10 mm.
