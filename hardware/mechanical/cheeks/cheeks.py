# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Oak side cheeks (decisions 160, 162, 234, 235) on an 8-channel unit: a concept model to look at.

The rear follows decisions 240 and 242: a third 2020 rail at the bottom rear, the rear panel square to the top
panels, and (242, the user 2026-12-27) 40 mm strips with 104 mm inside at the rear for three rows: on a channel
a row of vents above the two inputs above the two direct outputs of decision 241. The power bay's rear strip
follows decision 250: jack and rocker on the bottom row, round exhaust holes above them.

Run with FreeCAD's GUI so the oak texture is stored in the document (FreeCAD 1.x):

    /Applications/FreeCAD.app/Contents/MacOS/FreeCAD cheeks.py

The command-line build (`.../Resources/bin/freecadcmd cheeks.py`) writes the same geometry and exports, but its
FCStd has no colours or texture. Outputs, next to this file: cheeks.FCStd (cheeks textured with oak-left.png /
oak-right.png, the frame, panels and controls as reference solids), cheek-left.step and cheek-right.step (the
two parts to route), assembly.step, checks.txt, freecad-view.png (GUI build only) and the meshes for
render_blender.py in build/ (not committed).

Axes: x across the unit (left to right, 0 = left cheek's inside face), y front to back (0 = front rail's inner
face), z up (0 = top of the bottom cover). The rails and top panels lie in a frame tilted about x by the panel
slope: u along the panel (0 = front rail's inner face), v normal to it (0 = panel underside).

Every value is a parameter below. FACT = from a project document; ASSUMED = not settled yet; PROPOSED =
Claude's proposal on record, not confirmed; DESIGN = chosen here for the visual, free to change.
"""
import json
import math
import os
import re
import sys

import FreeCAD as App
import Part
import MeshPart
from FreeCAD import Vector as V

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OUT)
import oak  # noqa: E402

# --- FACT: docs/MECHANICAL.md (decisions 106, 108, 160, 162, 205, 235, 242) ---
STRIP = 40.0            # strip pitch (decision 242; 35 before)
CHANNELS = 8            # shown with 8 channels (the user, 2026-12-21); the prototype has 4, the cheeks are the same
MASTER_SPAN, BAY_SPAN = 140.0, 35.0     # master and power bay keep their widths (decisions 162, 242)
INSIDE_W = STRIP * CHANNELS + MASTER_SPAN + BAY_SPAN
PANEL_W = STRIP - 0.2    # strip panel width (0.2 gap)
MASTER_W = MASTER_SPAN - 0.2
BAY_W = BAY_SPAN - 0.2
PRINT_W = {"channel": 34.8, "master": 139.8, "bay": 34.8}   # widths the legend images (labels.py) are drawn for
PANEL_T = 1.6
RAIL = 20.0             # 2020 profile
CONTROL = 320.0         # between the rails' inner faces
FRONT_H = 20.0          # inside height at the front: the front rail on the cover
CARD_GAP = 1.0          # card front edge behind the front rail's inner face
CARD_U0 = 3.4           # card's left edge from the panel's left edge (39.8 panel, 33 card, centred)
RELIEF = 5.0            # cheek relief, both cheeks, between the rails (decision 235)
LIP_BELOW = 1.4         # relief's top edge below the panel underside: the lip of about 3 mm with the panel
WOOD_MIN = 6.0          # oak at least 6 mm thick everywhere (Annex S, decision 235)
SHIELD_T = 0.5          # bare aluminium on the floor of the right relief (decision 235)
COVER_T = 0.8           # bottom cover (the Kantoflex sheet of the open proposal; make not settled)

# --- decisions 240, 242: third rail at the bottom rear; three rows of jacks or vents between the rear rails ---
REAR_H = 104.0          # inside height at the rear panel (84 before decision 242)

# --- rear connectors: Rean NYS216 from its footprint; its height is ASSUMED (0.61 in on a distributor listing) ---
JACK_W, JACK_L, JACK_H = 17.7, 24.5, 15.5   # across the pin rows, behind the panel, above the board
JACK_NOSE = 8.5         # bushing from the housing's front face
JACK_PADS = 19.5        # across the solder pads
JACK_SIDE = 20.0        # channel: L and R side by side on a flat row board (decision 242)
ROW_UNDER = 3.6         # master row boards: PCB and solder tails under the jacks (estimate)
ROW_PITCH = JACK_H + ROW_UNDER + 0.6
LIFT_PCB, LIFT_PROUD = 24.2, 2.5            # FACT (decision 254): ground-lift button's board behind the rear strip (248,
                                            # "about"), its cap's face above the strip when released
# --- main output XLR (decision 244): Neutrik NC3MAV, mounted from behind on its own board; FACT from Neutrik's
# drawing ST-NC3MAV index C as recorded with the decision, except where marked ---
XLR_SIDE = 25.3         # square body behind the rear strip
XLR_HOLE = 22.0         # panel cutout, at least
XLR_BARREL = 21.6       # front ring through the cutout: DESIGN, just under the cutout (not dimensioned here)
XLR_RING = 1.1          # front ring proud of the 1.6 mm strip (2.7 ahead of the mounting face)
XLR_SCREW = 19.8        # two fixing holes of 3.2 mm, this far apart both ways on one diagonal: top left and
#                         bottom right seen from behind the mixer; screw 2.9 x 8 mm, its head 5.6 x 2.2 ESTIMATED
XLR_PCB = 24.0          # mounting face to the board's component face
XLR_BODY = 16.2         # body behind the mounting face: it ends 7.8 mm above the board (hardware/master-xlr)
XLR_TAIL = 3.5          # pin tails beyond the board's component face
XLR_PIN = 3.81          # pins from the axis: 1 and 2 beside it, 3 below
XLR_BOARD = (54.0, 31.0, 16.0)   # XLR board across, up, and its top edge above the axis (hardware/master-xlr)
XLR_PITCH = 28.0        # between the two connectors
XLR_EDGE = 16.5         # right connector's axis from the strip's edge (DESIGN, as drawn since decision 243)

# --- PROPOSED: decision 234 construction, not yet confirmed ---
CHEEK_T = 20.0          # 18-20 mm blank
POCKET = 4.0            # rail pocket depth
POCKET_CLR = 0.1        # per side (20.2 mm pocket)
RAIL_OVER = 4.0         # rail longer than the inside width, per end
M5_CLR = 5.5
CBORE_D, CBORE_DEPTH = 11.0, 6.0   # washer counterbore from the outside

# --- the cheek's outline past the frame (the user, 2026-12-21: about 5 mm each way, so no rail end shows) ---
# front and bottom a little more, so the oak around the rail pockets keeps WOOD_MIN
EXT_FRONT = 6.5         # in front of the front rail
EXT_TOP = 5.0           # above the panels' top face
EXT_REAR = 5.0          # behind the rear strips
EXT_BOTTOM = 5.5        # below the bottom cover

# --- DESIGN: for the visual only ---
EDGE_R = 2.0            # round-over on the outside edges
FOOT_D, FOOT_H = 20.0, 5.0
FOOT_IN = 35.0          # foot centre from the cheek's front and rear ends

# --- the slope: front rail's lower front corner on the cover, inside height REAR_H at the rear end ---
L = CONTROL + 2 * RAIL
lo, hi = 0.0, 0.5
for _ in range(60):
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if L * math.sin(mid) + RAIL * math.cos(mid) < REAR_H else (lo, mid)
A = (lo + hi) / 2
S, C = math.sin(A), math.cos(A)
Z0 = RAIL * (S + C)
PL = App.Placement(V(0, 0, Z0), App.Rotation(V(1, 0, 0), math.degrees(A)))
M = PL.toMatrix()


def G(u, v):
    """Tilted (u, v) to global (y, z)."""
    return u * C - v * S, u * S + v * C + Z0


def T(s):
    s = s.copy()
    s.transformShape(M)
    return s


def lbox(x0, x1, u0, u1, v0, v1):
    return T(Part.makeBox(x1 - x0, u1 - u0, v1 - v0, V(x0, u0, v0)))


def gbox(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    return shapes[0].fuse(shapes[1:]).removeSplitter() if len(shapes) > 1 else shapes[0]


def compound(shapes):
    return Part.makeCompound(shapes)


U_REAR = CONTROL + RAIL               # rear strips' inner face: flat on both rear rails, 90 deg to the top panels
U_BACK = U_REAR + PANEL_T + EXT_REAR  # cheek's rear end, parallel to the rear strips
Z_BOT = -COVER_T - EXT_BOTTOM         # cheek's underside
V_BOT = -(CONTROL * S + Z0) / C       # bottom rear rail's underside: its lower front corner on the cover
REAR_GAP = -V_BOT - 2 * RAIL          # clear between the two rear rails
V_MID = -RAIL - REAR_GAP / 2
Y_COVER = G(U_REAR, -(U_REAR * S + Z0) / C)[0]    # rear strips' inner face at the cover
U_FRONT = -RAIL - EXT_FRONT           # cheek's front end, parallel to the front rail's face
V_TOP = PANEL_T + EXT_TOP             # cheek's top edge, parallel to the panels
RAILS = ((-RAIL, 0.0), (CONTROL, 0.0), (CONTROL, V_BOT + RAIL))   # each rail's front face u and top face v
ROWS = [V_MID + r * ROW_PITCH + ROW_UNDER / 2 for r in (1, 0, -1)]   # three rear rows, top to bottom (decision 242)
SLOT_H = 15.0           # exhaust slots 2 x 15 mm at 4 mm pitch (decision 242)
# --- decision 250: power bay rear strip, jack and rocker on the bottom row, round exhaust holes above them ---
BAY_HOLE, BAY_PITCH, BAY_ROWS = 3.0, 4.5, 7     # round holes (decision 235), staggered, rows of 7 and 6
BAY_HOLE_TOP = 2.0      # first row's upper edge below the upper rear rail
BAY_SIDE = 8.2          # jack and rocker centres either side of the strip's centreline
POWER_SCREW = 19.0      # KPJX-PM-4S: its two M2.5 screws, upright (decision 182)
ROCKER_CUT = 19.4       # rocker cutout along v, for a 1.6 mm panel (decision 157)
LEGEND_TOP = 14.2 + 2.3 + 0.65   # legend frame's top above the jack centre (rear_labels.py, proposed)


def bay_holes(w):
    """Centres (x from the strip's left edge, v) of the bay's exhaust holes."""
    out = []
    for r in range(BAY_ROWS):
        n = 7 - r % 2
        v = -RAIL - BAY_HOLE_TOP - BAY_HOLE / 2 - r * BAY_PITCH * math.sqrt(3) / 2
        out += [(w / 2 + BAY_PITCH * (k - (n - 1) / 2), v) for k in range(n)]
    return out


def rear_layout(kind, w):
    """Rear connectors and legends of one strip: (legend, x from the strip's left edge, v, type). PROPOSED legends
    and master arrangement (decisions 241-243). Seen from the rear the larger x is on the left, so L stands there."""
    if kind == "channel":
        return [("IN L/MONO", w / 2 + JACK_SIDE / 2, ROWS[1], "jack"), ("IN R", w / 2 - JACK_SIDE / 2, ROWS[1], "jack"),
                ("DIRECT L", w / 2 + JACK_SIDE / 2, ROWS[2], "jack"), ("DIRECT R", w / 2 - JACK_SIDE / 2, ROWS[2], "jack"),
                ("", 2.9, ROWS[0], "vent9")]
    if kind == "master":
        xl, xr = XLR_EDGE + XLR_PITCH, XLR_EDGE
        col = [w - 9.9 - JACK_SIDE * k for k in range(4)]       # four columns at the right, 20 mm apart
        out = [("MAIN L", xl, (ROWS[1] + ROWS[2]) / 2, "xlr"), ("MAIN R", xr, (ROWS[1] + ROWS[2]) / 2, "xlr"),
               ("BOOTH L", xl, ROWS[0], "jack"), ("BOOTH R", xr, ROWS[0], "jack"),
               ("SC IN", col[3], ROWS[0], "jack"), ("GND LIFT", col[2], ROWS[0], "switch"),
               ("", w - 36.9, ROWS[0], "vent9")]
        for k, name in enumerate(("SEND 1 L", "SEND 1 R", "SEND 2 L", "SEND 2 R")):
            out.append((name, col[k], ROWS[1], "jack"))
        for k, name in enumerate(("RETURN 1 L", "RETURN 1 R", "RETURN 2 L", "RETURN 2 R")):
            out.append((name, col[k], ROWS[2], "jack"))
        return out
    return [("24 V DC", w / 2 - BAY_SIDE, ROWS[2], "power"), ("POWER", w / 2 + BAY_SIDE, ROWS[2], "rocker"),
            ("", w / 2, -RAIL - BAY_HOLE_TOP, "holes")]


# ---------------------------------------------------------------- cheeks
def cheek(side):
    xi = 0.0 if side == "left" else INSIDE_W               # inside face
    xo = xi - CHEEK_T if side == "left" else xi + CHEEK_T  # outside face
    into = -1 if side == "left" else 1                     # from the inside face into the wood
    ya, za = G(U_FRONT, V_TOP)                             # front, top
    vb = (Z_BOT - U_FRONT * S - Z0) / C
    yb, zb = G(U_FRONT, vb)                                # front, bottom
    yc, zc = G(U_BACK, (Z_BOT - U_BACK * S - Z0) / C)      # rear, bottom
    yd, zd = G(U_BACK, V_TOP)                              # rear, top: 90 deg
    pts = [V(min(xi, xo), y, z) for y, z in ((ya, za), (yb, zb), (yc, zc), (yd, zd))]
    solid = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(CHEEK_T, 0, 0))
    # round over the outside face's edges
    try:
        edges = [e for e in solid.Edges if all(abs(p.Point.x - xo) < 1e-6 for p in e.Vertexes)]
        solid = solid.makeFillet(EDGE_R, edges)
    except Part.OCCError:
        pass
    eps = 0.5

    def into_x(depth):   # x range from the inside face 'depth' into the wood, a little past the face
        return (xi - depth, xi + eps) if side == "left" else (xi - eps, xi + depth)

    # relief: between the rails' inner faces, from LIP_BELOW under the panel down to the cover
    x0, x1 = into_x(RELIEF)
    relief = lbox(x0, x1, 0.0, CONTROL, -200.0, -LIP_BELOW).common(gbox(x0, x1, -100, 500, 0.0, 200))
    # rail pockets, tilted with the rails
    x0, x1 = into_x(POCKET)
    pockets = [lbox(x0, x1, u - POCKET_CLR, u + RAIL + POCKET_CLR, v - RAIL - POCKET_CLR, v + POCKET_CLR) for u, v in RAILS]
    # M5 through each rail end into the profile's core bore, washer counterbore from outside
    holes = []
    for u, v in RAILS:
        y, z = G(u + RAIL / 2, v - RAIL / 2)
        xs = min(xi, xo) - 1
        holes.append(Part.makeCylinder(M5_CLR / 2, CHEEK_T + 2, V(xs, y, z), V(1, 0, 0)))
        xc = xo - 1 if side == "left" else xo - CBORE_DEPTH
        holes.append(Part.makeCylinder(CBORE_D / 2, CBORE_DEPTH + 1, V(xc, y, z), V(1, 0, 0)))
    return solid.cut(fuse([relief] + pockets + holes)).removeSplitter()


def shield():
    x1 = INSIDE_W + RELIEF
    return lbox(x1 - SHIELD_T, x1, 2.0, CONTROL - 2.0, -200.0, -LIP_BELOW - 2.0).common(
        gbox(x1 - SHIELD_T, x1, -100, 500, 2.0, 200))


def feet():
    out = []
    yb = G(U_FRONT, 0)[0]
    y_back = G(U_BACK, (Z_BOT - U_BACK * S - Z0) / C)[0]
    for xc in (-CHEEK_T / 2, INSIDE_W + CHEEK_T / 2):
        for y in (yb + FOOT_IN, y_back - FOOT_IN):
            out.append(Part.makeCylinder(FOOT_D / 2, FOOT_H, V(xc, y, Z_BOT - FOOT_H)))
    return compound(out)


# ---------------------------------------------------------------- frame (reference)
def rail(u0, vt):
    """Simplified 2020 profile: T-slots 6.2 mm open, centre bore 4.2 mm."""
    x0, x1 = -RAIL_OVER, INSIDE_W + RAIL_OVER
    lx = x1 - x0
    body = Part.makeBox(lx, RAIL, RAIL, V(x0, u0, vt - RAIL))
    cuts = []
    uc, vc = u0 + RAIL / 2, vt - RAIL / 2
    for (du, dv) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        for w, d0, d1 in ((6.2, 0.0, 1.8), (11.0, 1.8, 6.0)):
            if du == 0:
                v0 = vc + dv * (RAIL / 2 - d1)
                v1 = vc + dv * (RAIL / 2 - d0)
                cuts.append(Part.makeBox(lx, w, abs(v1 - v0), V(x0, uc - w / 2, min(v0, v1))))
            else:
                a0 = uc + du * (RAIL / 2 - d1)
                a1 = uc + du * (RAIL / 2 - d0)
                cuts.append(Part.makeBox(lx, abs(a1 - a0), w, V(x0, min(a0, a1), vc - w / 2)))
    cuts.append(Part.makeCylinder(2.1, lx, V(x0, uc, vc), V(1, 0, 0)))
    return T(body.cut(fuse(cuts)))


def cover():
    return gbox(0.2, INSIDE_W - 0.2, G(-RAIL, -RAIL)[0], Y_COVER, -COVER_T, 0)


def panel_spans():
    """(x0, width, kind) of every top panel, left to right."""
    out = [(i * STRIP + 0.1, PANEL_W, "channel") for i in range(CHANNELS)]
    out.append((CHANNELS * STRIP + 0.1, MASTER_W, "master"))
    out.append((CHANNELS * STRIP + MASTER_SPAN + 0.1, BAY_W, "bay"))
    return out


# channel strip controls: (kind, d, u on the card, extra); MECHANICAL.md table (decisions 205, 222, 228, 233)
FADER_D, FADER_U, TRAVEL = 57.0, 25.5, 60.0
CH = [("pot", 303, 8.5, "black"), ("button", 303, 24.5, "white"),
      ("jack35", 281, 8.5, None), ("jack35", 281, 24.5, None),
      ("pot", 261, 8.5, "black"), ("button", 261, 24.5, "white"),
      ("big", 236, 16.5, "red"),
      ("button", 216.875, 8.5, "white"), ("button", 205.125, 8.5, "white"), ("pot", 211, 24.5, "black"),
      ("pot", 173, 10.0, "blue"), ("pot", 151, 23.0, "blue"),
      ("button", 127, 5.0, "green"), ("button", 127, 16.5, "green"), ("button", 127, 28.0, "green"),
      ("button", 110.75, 8.5, "yellow"), ("button", 99, 8.5, "red"), ("pot", 107, 24.5, "black")]
METER_U, METER_CLIP = 4.0, 78.0
CH_LEDS = ["red", "yellow", "yellow", "green", "green", "green", "green", "green"]


def master_controls():
    """From the master panel's third draft (hardware/master/scripts/panel_draft.py, 104.8 mm wide, centred here
    on the 139.8 mm panel of decision 162): a draft, not checked against the master PCB."""
    sys.path.insert(0, os.path.join(OUT, "..", "..", "master", "scripts"))
    import panel_draft as md
    off = (MASTER_W - md.PW) / 2 - CARD_U0
    knob_col = {"AMOUNT": "mustard", "RELEASE": "mustard", "MIX": "mustard", "SC LPF": "forest",
                "THRESHOLD": "forest", "DECAY": "forest", "DEPTH": "forest", "SEND 1": "blue",
                "SEND 2": "blue", "RETURN 1": "blue", "RETURN 2": "blue"}
    out = []
    for name, x, d, kind, arg in md.controls(188.6 - md.AUX_HI_DY, 134.3 + md.AUX_LO_DY):
        if kind == "pot":
            out.append(("pot", d, x + off, knob_col.get(name, "black")))
        elif kind == "button":
            out.append(("button", d, x + off, arg))
        elif kind == "jack63":
            out.append(("jack63", d, x + off, None))
        elif kind == "led":
            out.append(("led", d, x + off, arg))
    for mx in md.METER_X:
        for i, (_, col) in enumerate(md.METER):
            out.append(("led", md.METER_TOP - 6 * i, mx + off, col))
    for i in range(len(md.GR)):
        out.append(("led", md.GR_TOP - 6 * i, md.GR_X + off, "yellow"))
    out.append(("fader", md.FADER_D, md.FADER_X + off, "white"))
    return out


# --- knobs and fader cap (decision 208), each drawn once about its own axis, z = 0 at its underside ---
# FACT: Thonk's page figures and Sifam drawing 05/LK080 issue 03 (the Sleek cap, linked from Thonk's page).
# ESTIMATED: read off Thonk's product photos; Thonk gives no drawing of the knobs. Measure a sample.
KNOB_GAP = 1.0                          # DESIGN: knob underside above the panel
DAVIES_D, DAVIES_H = 12.0, 16.0         # FACT (Thonk 1900h clone, T18): base diameter, height
DAVIES_TOP = 11.0                       # ESTIMATED: across the ridges at the top
DAVIES_FLUTES = 10                      # ESTIMATED: count them on a sample
DAVIES_FLUTE_R, DAVIES_FLUTE_DEEP = 1.8, 0.6    # ESTIMATED: groove radius, depth at the top
DAVIES_SMOOTH = 4.5                     # ESTIMATED: the grooves run out this far above the underside
DAVIES_LINE = (0.8, 1.0, 4.4)           # ESTIMATED: pointer width, from and to radius (top face only)
MXR_D, MXR_H = 19.0, 15.5               # FACT (Thonk Mini MXR, T18): skirt diameter, height
MXR_SKIRT_H = 2.5                       # ESTIMATED: plain round skirt with an upright rim
MXR_GRIP, MXR_TOP = 16.2, 15.4          # ESTIMATED: across the ridges above the skirt and at the top
MXR_FLUTES = 10                         # ESTIMATED: count them on a sample
MXR_FLUTE_R, MXR_FLUTE_DEEP = 6.0, 0.75  # ESTIMATED: broad shallow grooves over the grip's whole height
MXR_LINE = (1.0, 1.5, 7.0)              # ESTIMATED: pointer width, from and to radius (top face)
MXR_DOT = (1.1, 8.8)                    # ESTIMATED: dot on the skirt, diameter and radius
# FACT: hardware/mechanical/fader-cap/fader_cap.py (printed cap, the user 2026-12-29); keep in step with it.
FCAP_W, FCAP_L, FCAP_H = 8.0, 11.0, 10.7        # across the slot, along the travel, height
FCAP_BAND = 2.5                         # straight band at the foot of the two finger faces
FCAP_SAG = 0.5                          # how far the finger faces are hollowed above the band
FCAP_TOP_L = 7.0                        # the top, along the travel
FCAP_TAPER = math.radians(2.0)          # the two side faces lean in
FCAP_EDGE = 0.4                         # outer edge radius
FCAP_LINE = 1.2                         # line across the top, square to the travel
FCAP_GAP = 1.2                          # the cap's underside above the panel (the lever's tip stops in its slot)
LEVER = (1.2, 4.0, 9.9)                 # FACT (decision 253, Same Sky PTNS2): lever across the slot, along the travel, above the panel


def _flat_edges(s, z):
    return [e for e in s.Edges if e.BoundBox.ZLength < 1e-6 and abs(e.BoundBox.ZMin - z) < 1e-6]


def _flutes(body, n, rc, z0, d0, z1, d1):
    """Cut n round grooves into a turned body: the groove axis stands d0 from the knob's axis at height z0 and d1 at
    z1, so a groove may fade out where its axis leans away from the surface. A ridge, not a groove, faces +y."""
    k = (d1 - d0) / (z1 - z0)
    za, zb = z0 - 2.0, z1 + 1.0
    a, b = V(d0 + k * (za - z0), 0, za), V(d1 + k * (zb - z1), 0, zb)
    cut = Part.makeCylinder(rc, (b - a).Length, a, b - a)
    for i in range(n):
        c = cut.copy()
        c.rotate(V(0, 0, 0), V(0, 0, 1), 90.0 + (i + 0.5) * 360.0 / n)
        body = body.cut(c)
    return body


def davies():
    """Thonk Davies 1900h clone: (body, pointer). One tapered body, its grooves fading out above a smooth foot."""
    r0, r1, h = DAVIES_D / 2, DAVIES_TOP / 2, DAVIES_H
    body = Part.makeCone(r0, r1, h)
    body = body.makeFillet(0.7, _flat_edges(body, h))
    rz = r0 - (r0 - r1) * DAVIES_SMOOTH / h
    body = _flutes(body, DAVIES_FLUTES, DAVIES_FLUTE_R, DAVIES_SMOOTH, rz + DAVIES_FLUTE_R,
                   h, r1 + DAVIES_FLUTE_R - DAVIES_FLUTE_DEEP)
    w, a, b = DAVIES_LINE
    return body, Part.makeBox(w, b - a, 0.25, V(-w / 2, a, h - 0.2))


def mini_mxr():
    """Thonk Mini MXR: (body, pointer and dot). Round skirt, fluted grip with a slight taper, flat top."""
    r, h, hs = MXR_D / 2, MXR_H, MXR_SKIRT_H
    skirt = Part.makeCylinder(r, hs)
    skirt = skirt.makeFillet(0.5, _flat_edges(skirt, hs))
    g0, g1 = MXR_GRIP / 2, MXR_TOP / 2
    grip = Part.makeCone(g0, g1, h - hs, V(0, 0, hs))
    grip = grip.makeFillet(0.5, _flat_edges(grip, h))
    d = MXR_FLUTE_R - MXR_FLUTE_DEEP
    grip = _flutes(grip, MXR_FLUTES, MXR_FLUTE_R, hs, g0 + d, h, g1 + d)
    w, a, b = MXR_LINE
    dd, dr = MXR_DOT
    mark = Part.makeBox(w, b - a, 0.25, V(-w / 2, a, h - 0.2)).fuse(Part.makeCylinder(dd / 2, 0.25, V(0, dr, hs - 0.2)))
    return skirt.fuse(grip).removeSplitter(), mark


def fader_cap():
    """Printed fader cap (hardware/mechanical/fader-cap): (body, line). x across the slot, y along the travel."""
    h, t = FCAP_H, math.tan(FCAP_TAPER)
    y0, yt = FCAP_L / 2, FCAP_TOP_L / 2
    cy, cz = yt - y0, h - FCAP_BAND                     # chord of the hollow
    c = math.hypot(cy, cz)
    my, mz = (y0 + yt) / 2 - FCAP_SAG * cz / c, (FCAP_BAND + h) / 2 + FCAP_SAG * cy / c    # arc's middle, toward the lever

    def P(y, z):
        return V(0, y, z)

    edges = [Part.makeLine(P(-y0, 0), P(y0, 0)), Part.makeLine(P(y0, 0), P(y0, FCAP_BAND)),
             Part.Arc(P(y0, FCAP_BAND), P(my, mz), P(yt, h)).toShape(), Part.makeLine(P(yt, h), P(-yt, h)),
             Part.Arc(P(-yt, h), P(-my, mz), P(-y0, FCAP_BAND)).toShape(), Part.makeLine(P(-y0, FCAP_BAND), P(-y0, 0))]
    body = Part.Face(Part.Wire(edges)).extrude(V(FCAP_W + 2, 0, 0))
    body.translate(V(-FCAP_W / 2 - 1, 0, 0))
    x0, xt = FCAP_W / 2, FCAP_W / 2 - h * t
    side = Part.Face(Part.makePolygon([V(-x0, 0, 0), V(x0, 0, 0), V(xt, 0, h), V(-xt, 0, h), V(-x0, 0, 0)]))
    side = side.extrude(V(0, FCAP_L + 2, 0))
    side.translate(V(0, -FCAP_L / 2 - 1, 0))
    body = body.common(side)
    try:
        body = body.makeFillet(FCAP_EDGE, [e for e in body.Edges if e.BoundBox.ZMax > 0.01])
    except Part.OCCError:
        pass
    return body, Part.makeBox(2 * xt - 0.1, FCAP_LINE, 0.25, V(-xt + 0.05, -FCAP_LINE / 2, h - 0.2))


SHAPES = {}                 # the three caps and their marks about their own axes, for web/ (filled by controls())
SCENE = []                  # every control as [kind, x, u, colour], for web/ (filled by controls())


def controls():
    """Reference solids on the panels, grouped by finish."""
    g = {}

    def add(key, s):
        g.setdefault(key, []).append(s)

    def at(x0, d, ucard):
        return x0 + CARD_U0 + ucard, CARD_GAP + d    # (x, u)

    top = PANEL_T
    for key, f, gap in (("pot", davies, KNOB_GAP), ("big", mini_mxr, KNOB_GAP), ("fader", fader_cap, FCAP_GAP)):
        body, mark = f()
        SHAPES[key] = body.translated(V(0, 0, gap))
        SHAPES[key + "_mark"] = mark.translated(V(0, 0, gap))
    for x0, w, kind in panel_spans():
        if kind == "channel":
            items = CH + [("fader", FADER_D, FADER_U, "grey")]
            items += [("led", METER_CLIP - 6 * i, METER_U, c) for i, c in enumerate(CH_LEDS)]
            screws = [x0 + w / 2]
        elif kind == "master":
            items = master_controls()
            screws = [x0 + 17.4, x0 + w - 17.4]
        else:
            items = [("power", 290 - CARD_GAP, w / 2 - CARD_U0, "green")]
            screws = [x0 + w / 2]
            for u in (144.0, 309.0):            # the power board's bracket screws (decision 188)
                add("screws", T(Part.makeCylinder(2.85, 1.65, V(x0 + w / 2, u, top))))
                SCENE.append(["screw", round(x0 + w / 2, 3), u, None])
        for xs in screws:                       # M3 button heads at each panel end (decision 120)
            for u in (-RAIL / 2, CONTROL + RAIL / 2):
                SCENE.append(["screw", round(xs, 3), u, None])
                add("screws", T(Part.makeCylinder(2.85, 1.65, V(xs, u, top))))
        for kind_i, d, uc, arg in items:
            x, u = at(x0, d, uc)
            SCENE.append([kind_i, round(x, 3), round(u, 3), arg])
            if kind_i in ("pot", "big"):        # Davies 1900h clone; Mini MXR on CUTOFF
                body, mark = SHAPES[kind_i], SHAPES[kind_i + "_mark"]
                add("knob_" + arg, T(body.translated(V(x, u, top))))
                add("pointers", T(mark.translated(V(x, u, top))))
            elif kind_i == "button":            # 8 mm printed cap, 2.5 mm proud
                b = Part.makeBox(8.0, 8.0, 2.5, V(x - 4, u - 4, top))
                try:
                    b = b.makeFillet(1.0, [e for e in b.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[-1].Point.z) > 1])
                except Part.OCCError:
                    pass
                add("cap_" + arg, T(b))
            elif kind_i in ("jack35", "jack63"):
                r, h = (4.0, 2.0) if kind_i == "jack35" else (6.5, 2.4)
                n = Part.makeCylinder(r, h, V(x, u, top)).cut(Part.makeCylinder(r * 0.45, h + 1, V(x, u, top - 0.5)))
                add("nuts", T(n))
            elif kind_i == "fader":             # slot 4.5 x 66 (decision 255), cap at 0 dB (75 % of travel)
                add("slots", T(Part.makeBox(4.5, 66.0, 0.02, V(x - 2.25, u - 33.0, top))))
                for us in (u - 35.5, u + 35.5):     # its two countersunk M2 screws, flush (decision 255)
                    add("screws", T(Part.makeCylinder(1.9, 0.04, V(x, us, top))))
                    add("slots", T(Part.makeCylinder(0.65, 0.06, V(x, us, top))))
                uf = u - TRAVEL / 2 + 0.75 * TRAVEL
                add("nuts", T(Part.makeBox(LEVER[0], LEVER[1], LEVER[2] + 1.5, V(x - LEVER[0] / 2, uf - LEVER[1] / 2, top - 2.0))))     # ends 0.5 mm inside the cap
                add("fader_" + arg, T(SHAPES["fader"].translated(V(x, uf, top))))
                add("fader_line", T(SHAPES["fader_mark"].translated(V(x, uf, top))))
            elif kind_i == "power":             # 3 mm LED in its clip (decision 168)
                add("nuts", T(Part.makeCylinder(3.05, 0.8, V(x, u, top)).cut(Part.makeCylinder(1.6, 2, V(x, u, top - 0.5)))))
                add("led_" + arg, T(Part.makeCylinder(1.5, 1.6, V(x, u, top))))
            elif kind_i == "led":
                add("bezels", T(Part.makeBox(5.0, 5.5, 0.03, V(x - 2.5, u - 2.75, top))))
                add("led_" + arg, T(Part.makeBox(4.0, 4.5, 0.06, V(x - 2.0, u - 2.25, top))))
    return {k: compound(v) for k, v in g.items()}


def panels():
    return compound([lbox(x0, x0 + w, -RAIL, CONTROL + RAIL, 0, PANEL_T) for x0, w, _ in panel_spans()])


def ucyl(x, v, r, u0, u1):
    """Cylinder along u (square to the rear strips)."""
    return T(Part.makeCylinder(r, u1 - u0, V(x, u0, v), V(0, 1, 0)))


def rear_parts():
    """Rear strips with their jacks, square to the top panels: strips, metal and plastic nuts, jack bodies, boards."""
    strips, nuts, bodies, boards = [], [], [], []
    ui, uo = U_REAR, U_REAR + PANEL_T                       # strip's inner and outer face
    above_cover = gbox(-1, INSIDE_W + 1, -100, 600, 0, 300)

    def jack(p, x, v, wx, wv):
        """One NYS216: hole in the strip p, nut and bushing outside, housing wx by wv inside."""
        nuts.append(ucyl(x, v, 7.0, uo, uo + 2.0).fuse(ucyl(x, v, 5.5, uo, ui + JACK_NOSE)).cut(ucyl(x, v, 3.3, ui, uo + 20)))
        bodies.append(lbox(x - wx / 2, x + wx / 2, ui - JACK_L, ui, v - wv / 2, v + wv / 2))
        return p.cut(ucyl(x, v, 5.7, ui - 1, uo + 1))

    for x0, w, kind in panel_spans():
        p = lbox(x0, x0 + w, ui, uo, -150, PANEL_T).common(above_cover)
        xc = x0 + w / 2
        for xs in ((xc,) if kind != "master" else (x0 + 17.4, x0 + w - 17.4)):    # M3 into both rails' back slots
            for v in (-RAIL / 2, V_BOT + RAIL / 2):
                nuts.append(ucyl(xs, v, 2.85, uo, uo + 1.65).cut(ucyl(xs, v, 1.0, uo + 0.6, uo + 3)))
        for name, dx, v, typ in rear_layout(kind, w):
            x = x0 + dx
            if typ == "jack":
                p = jack(p, x, v, JACK_W, JACK_H)
            elif typ == "vent9":                # nine slots, dx = the first slot's left edge
                for k in range(9):
                    p = p.cut(lbox(x + 4 * k, x + 2 + 4 * k, ui - 1, uo + 1, v - SLOT_H / 2, v + SLOT_H / 2))
            elif typ == "holes":                # the bay's round exhaust holes (decisions 235, 250)
                for hx, hv in bay_holes(w):
                    p = p.cut(ucyl(x0 + hx, hv, BAY_HOLE / 2, ui - 1, uo + 1))
            elif typ == "power":                # power jack KPJX-PM-4S, upright (decision 182)
                p = p.cut(ucyl(x, v, 6.5, ui - 1, uo + 1))
                f = lbox(x - 7.1, x + 7.1, uo, uo + 2, v - 12.6, v + 12.6)
                bodies.append(f.fuse(ucyl(x, v, 4.95, ui - 10, uo + 1)).cut(ucyl(x, v, 4.0, uo - 4, uo + 3)))
            elif typ == "rocker":               # power rocker, upright (decision 157)
                bodies.append(lbox(x - 7.5, x + 7.5, uo, uo + 2, v - 10.5, v + 10.5).fuse(
                    lbox(x - 6.3, x + 6.3, ui - 14, uo + 1, v - 9.5, v + 9.5)).fuse(
                    lbox(x - 5.0, x + 5.0, uo + 1, uo + 4, v - 8, v)))
                p = p.cut(lbox(x - 6.45, x + 6.45, ui - 1, uo + 1, v - ROCKER_CUT / 2, v + ROCKER_CUT / 2))
            elif typ == "xlr":                  # NC3MAV behind the strip, its ring through the cutout (decision 244)
                p = p.cut(ucyl(x, v, XLR_HOLE / 2, ui - 1, uo + 1))
                d = XLR_SCREW / 2
                for sx, sv in ((d, d), (-d, -d)):   # seen from the rear the larger x is on the left
                    p = p.cut(ucyl(x + sx, v + sv, 1.6, ui - 1, uo + 1))
                    nuts.append(ucyl(x + sx, v + sv, 2.8, uo, uo + 2.2).cut(ucyl(x + sx, v + sv, 1.1, uo + 1.2, uo + 3)))
                body = lbox(x - XLR_SIDE / 2, x + XLR_SIDE / 2, ui - XLR_BODY, ui, v - XLR_SIDE / 2, v + XLR_SIDE / 2)
                body = body.fuse(ucyl(x, v, XLR_BARREL / 2, ui - 1, uo + XLR_RING))
                bodies.append(body.cut(ucyl(x, v, 8.6, ui - 10, uo + XLR_RING + 1)))
                for px, pv in ((XLR_PIN, 0), (-XLR_PIN, 0), (0, -XLR_PIN)):     # pins 1, 2, 3 and their tails
                    nuts.append(ucyl(x + px, v + pv, 1.2, ui - 10, uo).fuse(
                        ucyl(x + px, v + pv, 0.6, ui - XLR_PCB - XLR_TAIL, ui - 10)))
            elif typ == "switch":               # ground-lift button: GPBS850L on the upright board, tall cap (decision 254)
                p = p.cut(lbox(x - 4.2, x + 4.2, ui - 1, uo + 1, v - 4.2, v + 4.2))             # 8.4 mm square hole
                cap = lbox(x - 4.0, x + 4.0, ui - LIFT_PCB + 11.2, uo + LIFT_PROUD, v - 4.0, v + 4.0)
                bodies.append(cap.fuse(lbox(x - 5.0, x + 5.0, ui - 1.3, ui - 0.3, v - 5.0, v + 5.0)))    # captive flange
                bodies.append(lbox(x - 4.25, x + 4.25, ui - LIFT_PCB, ui - LIFT_PCB + 8.5, v - 4.25, v + 4.25))
                boards.append(lbox(x - 8.0, x + 8.0, ui - LIFT_PCB - 1.6, ui - LIFT_PCB, v - 8.0, v + 8.0))
        if kind == "channel":                   # two flat row boards: inputs above direct outputs (decisions 241, 242)
            for v in ROWS[1:]:
                boards.append(lbox(x0 + 0.15, x0 + w - 0.15, ui - 45, ui - 0.5, v - JACK_H / 2 - 1.6, v - JACK_H / 2))
        elif kind == "master":                  # row boards: booth pair, SC IN, and two rows of four (decision 243)
            for xa, xb, v in ((3.5, 57.5, ROWS[0]), (w - 80.0, w - 40.0, ROWS[0]), (w - 80.0, w - 0.15, ROWS[1]),
                              (w - 80.0, w - 0.15, ROWS[2])):
                boards.append(lbox(x0 + xa, x0 + xb, ui - 45, ui - 0.5, v - JACK_H / 2 - 1.6, v - JACK_H / 2))
            bw, bh, top = XLR_BOARD             # the XLR board, parallel to the strip behind both connectors
            xm, vm = x0 + XLR_EDGE + XLR_PITCH / 2, (ROWS[1] + ROWS[2]) / 2
            boards.append(lbox(xm - bw / 2, xm + bw / 2, ui - XLR_PCB - 1.6, ui - XLR_PCB, vm + top - bh, vm + top))
        strips.append(p)
    return compound(strips), compound(nuts), compound(bodies), compound(boards)


def cheek_screws():
    """Stainless M5 socket heads on washers in the counterbores (decision 234)."""
    out = []
    for xo, d in ((-CHEEK_T, 1), (INSIDE_W + CHEEK_T, -1)):
        for u, v in RAILS:
            y, z = G(u + RAIL / 2, v - RAIL / 2)
            xw = xo + d * CBORE_DEPTH                  # counterbore floor
            washer = Part.makeCylinder(5.0, 1.0, V(xw, y, z), V(-d, 0, 0))
            head = Part.makeCylinder(4.25, 4.5, V(xw - d * 1.0, y, z), V(-d, 0, 0))
            sock = Part.makeCylinder(2.3, 3.0, V(xw - d * 3.0, y, z), V(-d, 0, 0))
            out.append(washer.fuse(head).cut(sock))
    return compound(out)


# ---------------------------------------------------------------- checks
def checks(cl, cr, parts):
    lines = [f"Panel slope {math.degrees(A):.2f} deg; panel underside {G(-RAIL, 0)[1]:.1f} mm above the cover at the "
             f"front end, {G(CONTROL + RAIL, 0)[1]:.1f} mm at the rear end (REAR_H {REAR_H})",
             f"Unit {INSIDE_W + 2 * CHEEK_T:.0f} mm wide ({INSIDE_W:.0f} inside), {cl.BoundBox.YLength:.1f} mm deep, "
             f"{cl.BoundBox.ZLength + FOOT_H:.1f} mm tall at the rear on its feet",
             "Oak left (each at least %.0f mm, decision 235):" % WOOD_MIN]
    for name, t in (("behind the relief", CHEEK_T - RELIEF), ("behind a rail pocket", CHEEK_T - POCKET),
                    ("between pocket and counterbore", CHEEK_T - POCKET - CBORE_DEPTH),
                    ("in front of the front rail pocket", EXT_FRONT - POCKET_CLR),
                    ("above the rail pockets", V_TOP - POCKET_CLR),
                    ("below the front rail pocket", G(-RAIL - POCKET_CLR, -RAIL - POCKET_CLR)[1] - Z_BOT),
                    ("below the bottom rear rail pocket", G(CONTROL - POCKET_CLR, V_BOT - POCKET_CLR)[1] - Z_BOT),
                    ("behind the rear rail pockets", U_BACK - U_REAR - POCKET_CLR)):
        lines.append(f"  {name}: {t:.1f} mm {'ok' if t >= WOOD_MIN else 'TOO THIN'}")
    lines.append(f"First card edge to the relief floor: {(STRIP - 33.0) / 2 + RELIEF:.1f} mm (5 mm needed; "
                 f"{(STRIP - 33.0) / 2:.1f} mm in plan to the lip, decision 251)")
    for n, s in (("left", cl), ("right", cr)):
        bb = s.BoundBox
        lines.append(f"Cheek {n}: volume {s.Volume / 1000:.0f} cm3, valid {s.isValid()}, "
                     f"blank {bb.XLength:.0f} x {bb.YLength:.0f} x {bb.ZLength:.0f} mm")
    lines.append(f"Relief's top edge {LIP_BELOW} mm under the panel underside: oak above it {LIP_BELOW + V_TOP:.1f} mm")
    lines.append(f"Shield {SHIELD_T} mm aluminium on the right relief floor, {INSIDE_W + RELIEF - SHIELD_T:.1f} mm from the left inside face")
    lines.append(f"Clear between the two rear rails: {REAR_GAP:.1f} mm; rear panel 90 deg to the top panels")
    need = 2 * ROW_PITCH + JACK_H + ROW_UNDER
    lines.append(f"  three rows (jack height assumed): {need:.1f} mm, {REAR_GAP - need:.1f} mm spare {'ok' if need <= REAR_GAP else 'DOES NOT FIT'}")
    need = JACK_SIDE + JACK_PADS
    lines.append(f"Channel rear strip {PANEL_W:.1f} mm: two jacks side by side over their solder pads {need:.1f} mm, "
                 f"{PANEL_W - need:.1f} mm spare {'ok' if need <= PANEL_W else 'DOES NOT FIT'}")
    rail_top, v = V_BOT + RAIL, ROWS[2]              # bay: bottom rear rail's top face, jack and rocker centres
    lines.append(f"Power bay rear strip {BAY_W:.1f} mm, jack and rocker on the bottom row (decision 250), above the bottom rear rail:")
    for name, low in (("jack hole", v - 6.5), ("jack screws (M2.5)", v - POWER_SCREW / 2 - 1.25), ("rocker cutout", v - ROCKER_CUT / 2)):
        lines.append(f"  {name}: {low - rail_top:.1f} mm {'ok' if low - rail_top >= 2.0 else 'TOO CLOSE'}")
    h = bay_holes(BAY_W)
    side = min(min(x for x, _ in h), BAY_W - max(x for x, _ in h)) - BAY_HOLE / 2
    gap = min(hv for _, hv in h) - BAY_HOLE / 2 - (v + LEGEND_TOP)
    lines.append(f"  exhaust: {len(h)} holes of {BAY_HOLE:.0f} mm, {len(h) * math.pi * BAY_HOLE ** 2 / 400:.2f} cm2, bars "
                 f"{BAY_PITCH - BAY_HOLE:.1f} mm; {side:.1f} mm to the strip's edges, {gap:.1f} mm above the legend frame "
                 f"{'ok' if side >= 2.0 and gap >= 2.0 else 'TOO CLOSE'}")
    for a in ("rear_jacks", "rear_boards"):
        for b in ("frame", "cover"):
            lines.append(f"  overlap of {a} and {b}: {parts[a].common(parts[b]).Volume:.2f} mm3")
    b = parts["rear_jacks"].Solids
    lines.append(f"  overlapping jack bodies: {sum(p.common(q).Volume > 0.01 for i, p in enumerate(b) for q in b[i + 1:] if p.BoundBox.intersect(q.BoundBox))}")
    with open(os.path.join(OUT, "checks.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


# ---------------------------------------------------------------- build
FINISH = {   # colour (sRGB 0..1); render_blender.py keys its materials on the same names
    "frame": (0.78, 0.79, 0.80), "shield": (0.90, 0.91, 0.92), "cover": (0.70, 0.71, 0.72),
    "panels": (0.06, 0.06, 0.07), "rear_strips": (0.06, 0.06, 0.07), "feet": (0.08, 0.08, 0.08),
    "screws": (0.75, 0.75, 0.76), "cheek_screws": (0.75, 0.75, 0.76), "nuts": (0.72, 0.72, 0.74),
    "rear_nuts": (0.72, 0.72, 0.74), "pointers": (0.95, 0.95, 0.95), "slots": (0.0, 0.0, 0.0),
    "bezels": (0.12, 0.12, 0.12), "rear_jacks": (0.14, 0.14, 0.15), "rear_boards": (0.05, 0.30, 0.16),
    "knob_black": (0.09, 0.09, 0.09), "knob_red": (0.49, 0.11, 0.11), "knob_blue": (0.13, 0.22, 0.43),
    "knob_mustard": (0.71, 0.54, 0.16), "knob_forest": (0.18, 0.32, 0.21),
    "cap_white": (0.92, 0.92, 0.90), "cap_green": (0.45, 0.80, 0.55), "cap_yellow": (0.95, 0.82, 0.35),
    "cap_red": (0.92, 0.40, 0.36),
    "fader_grey": (0.55, 0.56, 0.58), "fader_white": (0.92, 0.92, 0.90), "fader_line": (0.04, 0.04, 0.04),
    "led_red": (0.88, 0.28, 0.25), "led_yellow": (0.90, 0.74, 0.23), "led_green": (0.27, 0.71, 0.42),
    "led_white": (0.93, 0.92, 0.90),
}


def main():
    cl, cr = cheek("left"), cheek("right")
    strips, rear_nuts, rear_jacks, rear_boards = rear_parts()
    parts = {"frame": compound([rail(*r) for r in RAILS]), "shield": shield(),
             "cover": cover(), "panels": panels(), "rear_strips": strips, "rear_nuts": rear_nuts,
             "rear_jacks": rear_jacks, "rear_boards": rear_boards,
             "feet": feet(), "cheek_screws": cheek_screws()}
    parts.update(controls())
    checks(cl, cr, parts)

    os.makedirs(os.path.join(OUT, "build"), exist_ok=True)
    texture = {}
    for side, s in (("left", cl), ("right", cr)):
        bb = s.BoundBox
        x = -CHEEK_T if side == "left" else CHEEK_T      # the outside face's plane, from the inside face
        texture[side] = oak.side_image(os.path.join(OUT, f"oak-{side}.png"), bb.YMin, bb.YMax, bb.ZMin, bb.ZMax,
                                       x, side, width=3072)
        s.exportStep(os.path.join(OUT, f"cheek-{side}.step"))

    every = dict(parts, cheek_left=cl, cheek_right=cr)
    compound(list(every.values())).exportStep(os.path.join(OUT, "assembly.step"))
    for name, s in every.items():                       # meshes for render_blender.py, in metres-free mm
        mesh = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05 if name.startswith("cheek") else 0.03 if name[:5] in ("knob_", "fader") else 0.1,
                                      AngularDeflection=0.2, Relative=False)
        mesh.write(os.path.join(OUT, "build", f"{name}.stl"))

    web(every)

    doc = App.newDocument("cheeks")
    gui = App.GuiUp
    for side, s in (("left", cl), ("right", cr)):
        o = doc.addObject("Part::FeaturePython", f"Cheek_{side}")
        o.Label = f"Cheek {side} (oak)"
        o.Shape = s
        if gui:
            from draftviewproviders.view_base import ViewProviderDraft
            ViewProviderDraft(o.ViewObject)
            o.ViewObject.addProperty("App::PropertyFile", "TextureImage", "Draft",
                                     "Oak image from oak.py; Coin stretches it over the shape's bounding box")
            o.ViewObject.ShapeColor = (1.0, 1.0, 1.0)    # the texture is multiplied by the colour
            o.ViewObject.TextureImage = texture[side]
    for name, s in parts.items():
        o = doc.addObject("Part::Feature", name)
        o.Shape = s
        if gui:
            o.ViewObject.ShapeColor = FINISH.get(name, (0.5, 0.5, 0.5))
            if name in ("frame", "shield", "cover", "screws", "cheek_screws", "nuts", "rear_nuts"):
                o.ViewObject.LineColor = (0.35, 0.35, 0.35)
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "cheeks.FCStd"))
    if gui:
        snapshot(doc)


def web(every):
    """Data for the 3D page in web/ and the label planes in render_blender.py: scene.json (one record per line: the
    frame's facts and controls, then the frame parts' meshes in mm) and the oak on each cheek's side, top and ends."""
    import numpy as np
    from PIL import Image
    out = os.path.join(OUT, "web")
    os.makedirs(out, exist_ok=True)
    bb = every["cheek_left"].BoundBox
    recs = [{"name": "unit", "deep": round(bb.YMax, 1), "high": round(bb.ZMax, 1), "slope": A, "z0": Z0, "u0": -RAIL, "length": L, "thick": PANEL_T, "inside": INSIDE_W,
             "cheek": CHEEK_T, "floor": Z_BOT - FOOT_H, "panels": panel_spans(), "print": PRINT_W,
             "rear": {"u": U_REAR + PANEL_T, "v0": V_BOT, "v1": 0.0, "slot": SLOT_H,
                      "layout": {k: rear_layout(k, w) for _, w, k in panel_spans()}},
             "controls": SCENE}]
    for name in ("cheek_left", "cheek_right", "frame", "shield", "cover", "rear_strips", "rear_nuts", "rear_jacks",
                 "rear_boards", "feet", "cheek_screws"):
        mesh = MeshPart.meshFromShape(Shape=every[name], LinearDeflection=0.05, AngularDeflection=0.2, Relative=False)
        pts, tri = mesh.Topology
        recs.append({"name": name, "v": [round(c, 2) for p in pts for c in p], "i": [k for t in tri for k in t]})
    for name, s in SHAPES.items():                      # caps about their own axes, z from the panel's top face
        mesh = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
        pts, tri = mesh.Topology
        recs.append({"name": "shape_" + name, "v": [round(c, 3) for p in pts for c in p], "i": [k for t in tri for k in t]})
    with open(os.path.join(out, "scene.json"), "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in recs) + "\n]\n")
    for side in ("left", "right"):
        bb = every["cheek_" + side].BoundBox
        px = 8.0
        ys = np.linspace(bb.YMin, bb.YMax, round(bb.YLength * px))
        zs = np.linspace(bb.ZMax, bb.ZMin, round(bb.ZLength * px))
        xs = np.linspace(0, CHEEK_T, round(CHEEK_T * px)) * (-1 if side == "left" else 1)
        planes = {}
        Y, Z = np.meshgrid(ys, zs)
        planes["side"] = (np.full_like(Y, xs[-1]), Y, Z)
        Y, X = np.meshgrid(ys, xs)
        planes["top"] = (X, Y, Y * math.tan(A) + bb.ZMin + 40.0)       # along the sloping top edge
        X, Z = np.meshgrid(xs, zs)
        planes["end"] = (X, np.full_like(X, bb.YMin), Z)
        for k, (x, y, z) in planes.items():
            rgb = oak.oak(x, y, z, side)
            Image.fromarray((rgb * 255).astype(np.uint8)).save(os.path.join(out, f"oak-{side}-{k}.jpg"), quality=88)


def look(view, d):
    """Point the camera along d with z up on the screen."""
    zc = V(*d).normalize() * -1
    xc = V(0, 0, 1).cross(zc).normalize()
    yc = zc.cross(xc)
    view.getCameraNode().orientation.setValue(*App.Rotation(xc, yc, zc, "ZYX").Q)
    view.fitAll()


def snapshot(doc):
    import FreeCADGui as Gui
    from PySide import QtCore
    Gui.updateGui()
    v = Gui.ActiveDocument.ActiveView
    v.setCameraType("Perspective")
    # front-left, above: the left cheek's outside and the panels
    look(v, (0.85, 1.0, -0.5))
    v.fitAll()
    Gui.updateGui()
    v.saveImage(os.path.join(OUT, "freecad-view.png"), 1600, 1000, "White")
    # inside of the right cheek: relief, lip, pockets and shield, panels hidden
    hide = [o for o in doc.Objects if not o.Name.startswith("Cheek_right") and o.Name != "shield"]
    for o in hide:
        o.ViewObject.Visibility = False
    look(v, (1.0, 0.12, -0.3))
    v.fitAll()
    Gui.updateGui()
    v.saveImage(os.path.join(OUT, "freecad-inside.png"), 1600, 800, "White")
    for o in hide:
        o.ViewObject.Visibility = True
    look(v, (0.85, 1.0, -0.5))
    # FreeCAD stores the texture's absolute path: a build in a Claude worktree points it at the main checkout,
    # where the file lands after the merge. After moving the folder elsewhere, run oak_texture.FCMacro once.
    for side in ("left", "right"):
        vo = doc.getObject(f"Cheek_{side}").ViewObject
        vo.TextureImage = re.sub(r"/\.claude/worktrees/[^/]+/", "/", vo.TextureImage)
    doc.save()
    for f in os.listdir(OUT):                 # FreeCAD keeps a backup on the second save
        if f.endswith(".FCBak"):
            os.remove(os.path.join(OUT, f))

    def quit_():
        # already saved: close the document first, or FreeCAD asks about unsaved changes and waits for a click
        App.closeDocument(doc.Name)
        Gui.getMainWindow().close()

    QtCore.QTimer.singleShot(300, quit_)


main()
