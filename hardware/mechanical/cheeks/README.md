# Oak side cheeks (concept model)

The two wedge oak cheeks (decisions 160, 162, 234, 235) on an 8-channel unit, 535 mm wide (`CHANNELS` in `cheeks.py`; the prototype has 4, with the same cheeks), with the three rails, bottom cover, shield, panels and controls as reference solids, and an oak texture to show the look. **A concept to look at, not a drawing to cut from**: the outline waits for a measured NYS216 (decision 242: strip pitch and row pitch) and the construction of decision 234 is still **[proposed]**.

![Overview](renders/hero.png)

Rebuild (FreeCAD 1.x GUI; it opens, builds, saves and closes by itself). `labels.py` is needed only when the panel art changes; it needs Chrome, a network connection for the font, and `logo_a.py` run first:

```
/Applications/FreeCAD.app/Contents/MacOS/FreeCAD cheeks.py
/Applications/FreeCAD.app/Contents/Resources/bin/python labels.py
/Applications/FreeCAD.app/Contents/Resources/bin/python rear_labels.py
/Applications/Blender.app/Contents/MacOS/Blender -b -P render_blender.py
```

The command-line build (`.../Resources/bin/freecadcmd cheeks.py`) gives the same geometry and exports, but an FCStd without colours or texture. `render_blender.py` takes `-- --samples N --views hero,top,side,rear,legends,knobs,fader,jacks,frame --percent 50` for quick tests.

Every dimension is a parameter at the top of `cheeks.py`, marked FACT (project document), ASSUMED (not settled), PROPOSED (on record, not confirmed) or DESIGN (chosen for the visual).

## Files

| File | What |
|---|---|
| `cheeks.FCStd` | the assembly; the cheeks carry the oak texture (`oak-left.png`, `oak-right.png`) |
| `cheek-left.step`, `cheek-right.step` | the two cheeks alone, in assembly position |
| `assembly.step` | everything |
| `checks.txt` | slope, size and the wood thickness checks of decision 235 |
| `freecad-view.png`, `freecad-inside.png` | FreeCAD views: overview, inside of the right cheek (relief, lip, pockets, shield) |
| `renders/hero.png`, `top.png`, `side.png`, `rear.png`, `legends.png`, `knobs.png`, `fader.png`, `jacks.png`, `frame.png` | Blender (Cycles) renders: overview, the panels from above, left cheek from outside, the rear, the master's rear legends close up, the first channel's knobs and its fader cap close up, the rear without its strips (jack bodies between the rails), the frame without panels or left cheek (right relief, lip, shield, pockets) |
| `web/` | the 3D page (rotate, pan, zoom): `index.html` with `scene.json` (the frame, and each knob and cap shape once) and the oak images from `cheeks.py` and the print from `labels.py`; three.js comes from a CDN. Look at it with `python3 -m http.server` in that folder |
| `labels.py` | the panels' legend print (`web/label-*.png`) from the panel art scripts, with the channel's current rows |
| `rear_labels.py` | the rear strips' preliminary legends (`web/label-rear-*.png`), from `rear_layout()` in `cheeks.py` through `web/scene.json`; run it after `cheeks.py`. Its `GROUPS` puts each stereo pair or single connector in a frame |
| `oak.py` | the oak recipe: growth rings around a pith axis along y (grain front to back), earlywood pore bands, pores; paints the FreeCAD texture; `render_blender.py` builds the same recipe as shader nodes |
| `oak_texture.FCMacro` | points the texture at the PNGs beside the open FCStd (see below) |

`build/` holds the meshes for Blender and is not committed.

## What is modelled

- Wedge outline: the front rail's lower front corner on the cover, inside height 20 mm at the front and 104 mm at the rear panel (decision 242), so the panels slope 13.6°. Strips 40 mm wide; master 140 mm and power bay 35 mm. The cheek reaches past the frame on every side, so no rail end shows (the user, 2026-12-21: about 5 mm each way): 6.5 mm in front of the front rail, 5 mm above the panels, 5 mm behind the rear strips, 5.5 mm below the cover. Front and bottom are a little over 5 mm to keep 6 mm of oak around the rail pockets. 2 mm round-over on the outside edges.
- Rear (decision 240, the user 2026-12-21, replacing decision 160's 60 mm and aluminium angle): a third 2020 rail at the bottom rear, straight below the upper one, and the rear panel at 90° to the top panels, flat on both rails and screwed into their back slots. 62.2 mm is clear between the rails for three rows at 19.7 mm (decision 242): on a channel a row of nine exhaust slots above IN L/R above OUT L/R (the direct outputs of decision 241), each pair side by side on a flat row board; on the master (decision 243, arrangement PROPOSED) the two main output XLRs (Neutrik NC3MAV, decision 244, figures from its drawing as recorded there: mounted from behind, so only the front ring and two screws show outside; the 25.3 mm square bodies and the XLR board 24 mm behind the strip are in `renders/jacks.png`) with the booth jacks above them, and four columns of jacks with SC IN, the ground-lift switch and exhaust slots in the top row. Preliminary legends stand above every rear connector, each group in a frame with its legends in a band along the top: the band is filled on outputs (legends left open in it) and only ruled off on inputs, with a key on the master's strip; each pair's band has its name in the middle (INPUT, DIRECT OUT, SEND 1, RETURN 1, BOOTH OUT, MAIN OUT) and L and R above the jacks, L/MONO where L alone works as mono (inputs, sends, returns); small print gives the XLR pins under MAIN OUT, the brick plug's pins under the power frame, balanced or not under the key, and the ground-lift toggle's ends (LIFT up, GND down, proposed); the power inlet carries the direct current symbol (`renders/legends.png`). The ground-lift switch is drawn as the GPBS850L button with its tall cap through an 8.4 mm square hole, its board 24.2 mm behind the strip (decision 254).
- Decision 234 (PROPOSED): 20 mm blank, a 20.2 mm square pocket 4 mm deep per rail end, tilted with the rails; M5 clearance hole with an 11 mm washer counterbore 6 mm deep from outside; stainless socket heads shown in them. The third rail has the same pocket and screw as the other two.
- Decision 235: a 5 mm relief in both cheeks between the rails' inner faces, from 1.4 mm under the panel underside (8 mm of oak above it) down to the cover; 0.5 mm aluminium shield on the floor of the right relief. Oak left: 15 mm behind the relief, 16 mm behind a pocket, 10 mm between pocket and counterbore (at least 6 mm needed).
- Reference only: simplified 2020 profiles 8 mm longer than the inside width, a plain 0.8 mm cover (the perforation is not drawn), black FR4 top panels and rear strips (exhaust slots, jacks), the rear jacks as plain blocks (NYS216 footprint; the 15.5 mm height is an unlabelled distributor figure, measure a sample), their boards, the power jack and the rocker (outlines estimated; on the bottom row under the bay's 46 round exhaust holes, decision 250), Ø20 × 5 mm feet under the cheeks, and the controls (knobs and fader caps as below) at the channel strip positions of `docs/MECHANICAL.md` and the master's third panel draft (`hardware/master/scripts/panel_draft.py`, centred on the 139.8 mm panel; a draft, not checked against the master PCB). The legends are in the renders and the 3D page only, not in the FreeCAD file; the master's come from the same draft. The legend images are still drawn for 34.8 mm channel strips and are shown centred on the 39.8 mm panels until the panel art follows decision 242.
- Knobs (decision 208) and fader caps (`renders/knobs.png`, `renders/fader.png`), each drawn once in `cheeks.py` and used by the FreeCAD file, the renders and the 3D page alike. Thonk publishes two figures for each knob and no drawing, so everything else about the knobs is read off its product photos and marked ESTIMATED in `cheeks.py`: check it on the samples.
  - Davies 1900h clone: 12 mm at the base and 16 mm tall (Thonk); one tapered body, 11 mm at the top, ten grooves that fade out 4.5 mm above the underside, a pointer line on the top face only (all estimated).
  - Mini MXR: 19 mm skirt and 15.5 mm tall (Thonk); a plain round skirt 2.5 mm high, a grip of 16.2 mm tapering to 15.4 mm with ten broad grooves over its whole height, a pointer line on the top and a dot on the skirt (all estimated).
  - Printed fader cap (`../fader-cap/`, the user 2026-12-29, in place of the Sifam Sleek proposed in decision 208): 8 mm across the slot, 11 mm along the travel, 10.7 mm tall, the two finger faces straight for 2.5 mm and then hollowed to a top 7 mm long, a 1.2 mm line across the top; its underside floats 1.2 mm above the panel, because the lever's tip stops in the cap's slot. The lever under it is 1.2 mm across the slot and 4 mm along the travel and ends 9.9 mm above the panel (decision 253). The shape is copied from `fader_cap.py` into `cheeks.py`: change both together. The fader scale's rail is 5.0 mm left of the slot's centre, 1 mm clear of the cap (`FADER_RAIL` in `panel_render.py`).
  - The knobs stand 1 mm above the panel (a choice for the view; the real height depends on the shaft and is to be checked on the samples, as is the fit over the pot nut).
- Faders: the 4.5 × 66 mm slot and the two countersunk M2 screws, flush with the panel (decision 255), as dark and steel shapes on the panel's surface, not cut into it.
- The button caps are still plain 8 mm blocks standing 2.5 mm proud; the printed cap has its own model in `../button-cap/`.

## Choices made here (not decisions)

- The relief stops at the cover's top face, so the cheek keeps its full thickness beside the cover edge and leaves no bottom opening wider than the cover's clearance (decision 235's 3 mm rule).
- The bottom rear rail is tilted with the panels, so its underside rises to about 4.7 mm above the flat cover at the back; how the cover fixes to it is open, as at the front rail.
- The cheek's front end follows the front rail's face, 13.6° off vertical, 6.5 mm in front of it.

## Texture in FreeCAD

FreeCAD's Part objects do not draw image textures, so the cheeks are `Part::FeaturePython` objects with Draft's view provider, which applies its `TextureImage` through Coin and restores it when the file opens (the Draft workbench must be installed, as it is by default). Coin stretches the image over the shape's bounding box, so `oak.py` paints exactly the cheek's side plane; the top and end faces get streaks of the same image, which is enough for a view, and the Blender renders show the true 3D grain.

FreeCAD stores the texture by its absolute path. The committed file points at this folder in the checkout it was built for (a build in a `.claude/worktrees/` folder points at the main checkout). In any other checkout, open `cheeks.FCStd`, run `oak_texture.FCMacro` (Macro > Macros… > Execute) and save, or rebuild.
