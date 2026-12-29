# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Example printed button cap and light shroud for the GPBS850L buttons (decision 75).

Run with FreeCAD's command line (FreeCAD 1.x):

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd button_cap.py

Writes, next to this file: button-cap.FCStd (assembly with the switch, LED, board and panel as
reference solids), STEP and STL files in print orientation, section.svg (cut through the plunger and the LED in the
three plunger positions) and checks.txt (collision checks over the plunger travel with the
smallest gaps).

Axes: x toward the rear of the card (the LED is at +x), y across the card, z up from the board's
top face; the origin is the plunger centre on the board.

Every value is a parameter below. FACT = from a datasheet or a project document; ASSUMED = not
verified, measure a sample; DESIGN = chosen here, free to change.
"""
import os
import sys

import FreeCAD as App
import Part
import MeshPart
from FreeCAD import Vector as V

OUT = os.path.dirname(os.path.abspath(__file__))

# --- FACT: docs/MECHANICAL.md, Panel stack (decision 107) ---
PCB_TO_PANEL = 10.0     # board top to panel underside
PANEL_T = 1.6           # FR4 panel
LED_DX = 5.9            # LED centre behind the plunger centre (MECHANICAL.md; floorplan.py)
LED_PAD_HALF = 1.45     # half length of the LED's pads across the card (channel-card.kicad_pcb, 1.42)

# --- FACT: CW Industries GPBS850L drawing Rev 2 (general tolerance +-0.3 mm) ---
BODY = 8.5              # body, square
BODY_H = 8.5            # body top above the board
LUG = 0.3               # side lug drawn on the body's front or rear face
PLUNGER_H = 5.5         # plunger top above the body, released
TIP_X, TIP_Y = 2.0, 3.0  # plunger tip: 2.0 along the pin rows (x here), 3.0 across them
COLLAR = 4.0            # plunger collar (4.0 +0/-0.2), square
TRAVEL_LOCK = 1.5       # released to latched
TRAVEL_FULL = 2.5       # released to fully pressed

# --- ASSUMED: not dimensioned on the drawing or not checked; measure a sample ---
TIP_H = 3.3             # height of the 2 x 3 tip above the collar (scaled from the drawing)
LED_L, LED_W, LED_H = 2.0, 1.25, 0.8    # 0805 LED body, long side across the card

# --- DESIGN: cap ---
CAP = 8.0               # visible cap, square (decision 195)
CAP_R = 1.0             # corner radius
HOLE_CLEAR = 0.2        # cap to panel hole, per side
TOP_T = 1.2             # lit face thickness (six 0.2 mm layers)
WALL = 0.8              # cap side wall (two 0.4 mm lines)
POST_WALL = 0.8         # wall of the socket post around the tip
FIT = 0.10              # socket oversize per side over the nominal tip; settle with the fit coupon
BODY_CLEAR = 0.2        # cap bottom to the body top at full press
CHAMFER = 0.4           # top edge
WINDOW_INSET = 1.0      # two-material cap: opaque border around the translucent window
WINDOW_R = 0.5

# --- DESIGN: fixed light shroud around the switch and its LED ---
SH_WALL = 0.8
SH_CLEAR_X = 0.15       # shroud to the body's lugged faces (front and rear)
SH_CLEAR_Y = 0.30       # shroud to the body's plain faces (covers the +-0.3 mm tolerance)
SH_GAP = 0.1            # shroud top to the panel underside
SH_ROOF = 0.4           # opaque roof over the LED so it does not shine through the FR4 panel
CH_REAR_CLEAR = 0.5     # LED to the channel's rear wall
CH_SIDE_CLEAR = 0.4     # LED pads to the channel's side walls
RAMP = 2.1              # 45 degree reflector at the top of the channel, run = rise

# --- FACT: rear panel, the ground-lift button SW901 on the master's upright rear board (decisions 248, 254) ---
REAR_PCB_TO_PANEL = 24.2    # board face to the rear piece's inner face: the PJ-612G's 1.2 mm collar + 23.0 mm body
                            # ("about" in decision 248: measure a sample jack, then set this)

# --- DESIGN: tall rear cap (decision 254): no LED, solid above the socket, captive behind the rear piece ---
REAR_PROUD = 2.5        # face above the rear piece's outer face, released (flush at full press)
FLANGE = 10.0           # captive flange, square: wider than the panel hole, so the cap cannot be pulled out
FLANGE_T = 1.0          # flat part of the flange
FLANGE_GAP = 0.3        # flange to the rear piece's inner face, released
LEAD_IN = 0.2           # socket mouth wider per side over the first 0.4 mm (printed mouth down)

# --- derived ---
PANEL_Z0 = PCB_TO_PANEL
PANEL_Z1 = PCB_TO_PANEL + PANEL_T
TIP_TOP = BODY_H + PLUNGER_H                        # released
CAP_Z0 = BODY_H + TRAVEL_FULL + BODY_CLEAR          # cap bottom, released
CAP_CEIL = TIP_TOP                                  # socket ceiling sits on the tip
CAP_Z1 = CAP_CEIL + TOP_T                           # lit face, released
SOCKET_DEPTH = CAP_CEIL - CAP_Z0
HOLE = CAP + 2 * HOLE_CLEAR
SH_H = PCB_TO_PANEL - SH_GAP
XI = BODY / 2 + LUG + SH_CLEAR_X                    # shroud inner half size, front to back
YI = BODY / 2 + SH_CLEAR_Y                          # shroud inner half size, across
CH_X1 = LED_DX + LED_W / 2 + CH_REAR_CLEAR          # channel rear inner face
CH_Y = LED_PAD_HALF + CH_SIDE_CLEAR                 # channel inner half width


LOG = []


def say(line):
    """FreeCAD's command line swallows say(): log to its console and to checks.txt."""
    LOG.append(line)
    App.Console.PrintMessage(line + "\n")


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rrect(w, h, r, z0, z1):
    """Prism with a rounded-rectangle outline, centred on the origin."""
    s = box(-w / 2, w / 2, -h / 2, h / 2, z0, z1)
    if r <= 0:
        return s
    vert = [e for e in s.Edges if abs(e.Vertexes[0].Z - e.Vertexes[1].Z) > 1e-6]
    return s.makeFillet(r, vert)


def chamfer_top(s, c):
    top = s.BoundBox.ZMax
    edges = [e for e in s.Edges if abs(e.BoundBox.ZMin - top) < 1e-6 and abs(e.BoundBox.ZMax - top) < 1e-6]
    return s.makeChamfer(c, edges)


def make_cap(fit=FIT):
    """Returns (whole cap, opaque body, translucent window), released position."""
    outer = chamfer_top(rrect(CAP, CAP, CAP_R, CAP_Z0, CAP_Z1), CHAMFER)
    hollow = rrect(CAP - 2 * WALL, CAP - 2 * WALL, max(CAP_R - WALL, 0.2), CAP_Z0, CAP_CEIL)
    sx, sy = TIP_X / 2 + fit, TIP_Y / 2 + fit
    post = box(-sx - POST_WALL, sx + POST_WALL, -sy - POST_WALL, sy + POST_WALL, CAP_Z0, CAP_CEIL)
    socket = box(-sx, sx, -sy, sy, CAP_Z0 - 0.01, CAP_CEIL)
    cap = outer.cut(hollow).fuse(post).cut(socket).removeSplitter()
    # the socket post hangs from the window, so it is printed with it (keeps each material one solid)
    win = rrect(CAP - 2 * WINDOW_INSET, CAP - 2 * WINDOW_INSET, WINDOW_R, CAP_CEIL, CAP_Z1 + 1).fuse(
        box(-sx - POST_WALL, sx + POST_WALL, -sy - POST_WALL, sy + POST_WALL, CAP_Z0 - 1, CAP_CEIL))
    window = cap.common(win).removeSplitter()
    body = cap.cut(win).removeSplitter()
    return cap, body, window


def chamfer_bottom(s, c):
    bot = s.BoundBox.ZMin
    edges = [e for e in s.Edges if abs(e.BoundBox.ZMin - bot) < 1e-6 and abs(e.BoundBox.ZMax - bot) < 1e-6]
    return s.makeChamfer(c, edges)


REAR_Z0 = REAR_PCB_TO_PANEL                         # rear piece, inner face
REAR_Z1 = REAR_PCB_TO_PANEL + PANEL_T               # rear piece, outer face
REAR_CAP_Z1 = REAR_Z1 + REAR_PROUD                  # cap face, released
FLANGE_Z1 = REAR_Z0 - FLANGE_GAP                    # flange's flat face toward the rear piece, released
FLANGE_RUN = (FLANGE - CAP) / 2                     # 45 degree underside, so it prints without support


def make_rear_cap(fit=FIT):
    """Tall cap for the rear ground-lift button, released position. Printed socket mouth down."""
    outer = chamfer_top(rrect(CAP, CAP, CAP_R, CAP_Z0, REAR_CAP_Z1), CHAMFER)
    flange = chamfer_bottom(rrect(FLANGE, FLANGE, CAP_R + FLANGE_RUN, FLANGE_Z1 - FLANGE_T - FLANGE_RUN, FLANGE_Z1),
                            FLANGE_RUN - 0.01)
    sx, sy = TIP_X / 2 + fit, TIP_Y / 2 + fit
    socket = box(-sx, sx, -sy, sy, CAP_Z0 - 0.01, CAP_CEIL).fuse(
        box(-sx - LEAD_IN, sx + LEAD_IN, -sy - LEAD_IN, sy + LEAD_IN, CAP_Z0 - 0.01, CAP_Z0 + 0.4))
    return outer.fuse(flange).cut(socket).removeSplitter()


def make_rear_refs():
    pcb = box(-9, 9, -9, 9, -1.6, 0)
    panel = box(-9, 9, -9, 9, REAR_Z0, REAR_Z1).cut(rrect(HOLE, HOLE, CAP_R + HOLE_CLEAR, REAR_Z0 - 1, REAR_Z1 + 1))
    return pcb, panel


def make_shroud():
    ring_o = box(-XI - SH_WALL, XI + SH_WALL, -YI - SH_WALL, YI + SH_WALL, 0, SH_H)
    chim_o = box(XI, CH_X1 + SH_WALL, -CH_Y - SH_WALL, CH_Y + SH_WALL, 0, SH_H)
    ring_i = box(-XI, XI, -YI, YI, -1, SH_H + 1)
    chim_i = box(XI - 0.01, CH_X1, -CH_Y, CH_Y, -1, SH_H - SH_ROOF)
    link = box(XI - 0.01, XI + SH_WALL + 0.01, -CH_Y, CH_Y, -1, SH_H - SH_ROOF)   # open the ring wall to the channel
    s = ring_o.fuse(chim_o).cut(ring_i).cut(chim_i).cut(link)
    zr = SH_H - SH_ROOF
    ramp = Part.Face(Part.makePolygon([V(CH_X1, -CH_Y, zr - RAMP), V(CH_X1, -CH_Y, zr), V(CH_X1 - RAMP, -CH_Y, zr),
                                       V(CH_X1, -CH_Y, zr - RAMP)])).extrude(V(0, 2 * CH_Y, 0))
    return s.fuse(ramp).removeSplitter()


def make_refs():
    pcb = box(-12, 14, -12, 12, -1.6, 0)
    body = box(-BODY / 2, BODY / 2, -BODY / 2, BODY / 2, 0, BODY_H)
    collar_top = TIP_TOP - TIP_H
    plunger = box(-COLLAR / 2, COLLAR / 2, -COLLAR / 2, COLLAR / 2, BODY_H - TRAVEL_FULL, collar_top).fuse(
        box(-TIP_X / 2, TIP_X / 2, -TIP_Y / 2, TIP_Y / 2, collar_top, TIP_TOP))
    led = box(LED_DX - LED_W / 2, LED_DX + LED_W / 2, -LED_L / 2, LED_L / 2, 0, LED_H)
    panel = box(-12, 14, -12, 12, PANEL_Z0, PANEL_Z1).cut(rrect(HOLE, HOLE, CAP_R + HOLE_CLEAR, PANEL_Z0 - 1, PANEL_Z1 + 1))
    return pcb, body, plunger, led, panel


def moved(s, dz):
    c = s.copy()
    c.translate(V(0, 0, dz))
    return c


def flipped(s, top):
    """Print orientation: upside down with the former top face on the bed."""
    c = s.copy()
    c.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    c.translate(V(0, 0, top))
    return c


def stl(shape, name):
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.01, AngularDeflection=0.1, Relative=False)
    mesh.write(os.path.join(OUT, name))


def section_svg(parts_by_state, path, h=19.0):
    """Cut on the y = 0 plane (through the plunger and the LED), one view per plunger position."""
    sc, w, gap = 22.0, 24.0, 3.0
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {(w + gap) * len(parts_by_state) * sc:.0f} {(h + 3) * sc:.0f}" '
         f'font-family="Helvetica, Arial, sans-serif" font-size="{0.75 * sc:.1f}">', '<rect width="100%" height="100%" fill="#ffffff"/>']
    for i, (title, parts) in enumerate(parts_by_state):
        ox = (i * (w + gap) + 9.5) * sc
        oy = (h - 2.0 + 2.2) * sc
        o.append(f'<text x="{ox - 9 * sc:.1f}" y="{1.3 * sc:.1f}" fill="#222">{title}</text>')
        for shape, fill, stroke in parts:
            d = []
            for wire in shape.slice(V(0, 1, 0), 0.0):
                pts = wire.discretize(Deflection=0.01)
                d.append("M" + " L".join(f"{ox + p.x * sc:.1f} {oy - p.z * sc:.1f}" for p in pts) + " Z")
            if d:
                o.append(f'<path d="{" ".join(d)}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="1"/>')
    o.append('</svg>')
    with open(path, "w") as f:
        f.write("\n".join(o))


def main():
    cap, cap_body, cap_window = make_cap()
    shroud = make_shroud()
    pcb, body, plunger, led, panel = make_refs()

    # --- checks over the travel ---
    ok = True
    fixed = [("switch body", body), ("panel", panel), ("shroud", shroud), ("LED", led)]
    say(f"cap {CAP} x {CAP} x {CAP_Z1 - CAP_Z0:.1f} mm, socket {TIP_X + 2 * FIT:.2f} x {TIP_Y + 2 * FIT:.2f} x {SOCKET_DEPTH:.1f} deep")
    say(f"panel hole {HOLE:.1f} mm square, corner radius {CAP_R + HOLE_CLEAR:.1f}")
    say(f"shroud {2 * (XI + SH_WALL):.1f} (front to back, {CH_X1 + SH_WALL + XI + SH_WALL:.1f} with the LED channel) x {2 * (YI + SH_WALL):.1f} x {SH_H:.1f} mm")
    for name, t in (("released", 0.0), ("latched", TRAVEL_LOCK), ("full press", TRAVEL_FULL)):
        c = moved(cap, -t)
        row = []
        for fname, f in fixed:
            vol = c.common(f).Volume
            dist = c.distToShape(f)[0]
            if vol > 1e-6:
                ok = False
            row.append(f"{fname} {'COLLIDES' if vol > 1e-6 else f'{dist:.2f}'}")
        face = CAP_Z1 - t - PANEL_Z1
        inhole = PANEL_Z1 - (CAP_Z0 - t)
        say(f"{name:10s}: face {face:+.1f} mm above the panel, {min(inhole, PANEL_T):.1f} mm of cap inside the hole; gaps: " + ", ".join(row))
    for fname, f in (("switch body", body), ("LED", led), ("panel", panel)):
        if shroud.common(f).Volume > 1e-6:
            ok = False
            say(f"shroud COLLIDES with the {fname}")
    if TIP_H < SOCKET_DEPTH:
        say(f"note: the socket ({SOCKET_DEPTH:.1f}) is deeper than the assumed tip ({TIP_H}); the cap would sit on the collar")
    for s, n in ((cap, "cap"), (cap_body, "cap body"), (cap_window, "cap window"), (shroud, "shroud")):
        if not s.isValid() or len(s.Solids) != 1:
            ok = False
            say(f"{n}: not one valid solid ({len(s.Solids)} solids)")

    # --- tall rear cap (ground-lift button, decision 254): checks over the travel ---
    rcap = make_rear_cap()
    rpcb, rpanel = make_rear_refs()
    say(f"rear cap {CAP} x {CAP} x {REAR_CAP_Z1 - CAP_Z0:.1f} mm, flange {FLANGE} x {FLANGE} x {FLANGE_T + FLANGE_RUN:.1f}, "
        f"board to rear piece {REAR_PCB_TO_PANEL} mm")
    for name, t in (("released", 0.0), ("latched", TRAVEL_LOCK), ("full press", TRAVEL_FULL)):
        c = moved(rcap, -t)
        row = []
        for fname, f in (("switch body", body), ("rear piece", rpanel)):
            vol = c.common(f).Volume
            if vol > 1e-6:
                ok = False
            row.append(f"{fname} {'COLLIDES' if vol > 1e-6 else f'{c.distToShape(f)[0]:.2f}'}")
        say(f"rear {name:10s}: face {REAR_CAP_Z1 - t - REAR_Z1:+.1f} mm above the rear piece, flange {REAR_Z0 - (FLANGE_Z1 - t):.1f} mm "
            f"behind it; gaps: " + ", ".join(row))
    if FLANGE <= HOLE:
        ok = False
        say("rear cap: the flange passes through the panel hole")
    if not rcap.isValid() or len(rcap.Solids) != 1:
        ok = False
        say(f"rear cap: not one valid solid ({len(rcap.Solids)} solids)")

    # --- FreeCAD document: assembly, released position ---
    doc = App.newDocument("button_cap")
    rear = [(n, moved(sh, 0)) for n, sh in (("Rear_cap", rcap), ("Rear_ref_board", rpcb), ("Rear_ref_switch_body", body),
                                            ("Rear_ref_plunger", plunger), ("Rear_ref_panel", rpanel))]
    for _, sh in rear:
        sh.translate(V(0, 40, 0))       # the rear set stands beside the top-panel set
    for name, shape in tuple(rear) + (("Cap_one_piece", cap), ("Cap_2mat_body", cap_body), ("Cap_2mat_window", cap_window), ("Shroud", shroud),
                        ("Ref_board", pcb), ("Ref_switch_body", body), ("Ref_plunger", plunger), ("Ref_LED", led), ("Ref_panel", panel)):
        doc.addObject("Part::Feature", name).Shape = shape
    doc.recompute()
    fcstd = os.path.join(OUT, "button-cap.FCStd")
    if os.path.exists(fcstd):
        os.remove(fcstd)            # otherwise FreeCAD leaves a dated .FCBak beside it
    doc.saveAs(fcstd)

    # --- print files: cap face down, shroud roof down ---
    p_cap, p_body, p_win = (flipped(s, CAP_Z1) for s in (cap, cap_body, cap_window))
    p_shroud = flipped(shroud, SH_H)
    p_cap.exportStep(os.path.join(OUT, "cap-one-piece.step"))
    Part.makeCompound([p_body, p_win]).exportStep(os.path.join(OUT, "cap-two-material.step"))
    p_shroud.exportStep(os.path.join(OUT, "shroud.step"))
    stl(p_cap, "cap-one-piece.stl")
    stl(p_body, "cap-two-material-body.stl")
    stl(p_win, "cap-two-material-window.stl")
    stl(p_shroud, "shroud.stl")
    p_rear = moved(rcap, -CAP_Z0)       # socket mouth on the bed: the flange's flat face stays up
    p_rear.exportStep(os.path.join(OUT, "cap-rear.step"))
    stl(p_rear, "cap-rear.stl")

    # --- fit coupon: five one-piece caps, socket oversize 0.00 to 0.20 mm per side, pointed end = tightest ---
    fits = [0.00, 0.05, 0.10, 0.15, 0.20]
    pitch = CAP + 2.0
    coupon = None
    for i, fit in enumerate(fits):
        c = flipped(make_cap(fit)[0], CAP_Z1)
        c.translate(V(i * pitch, 0, 0))
        coupon = c if coupon is None else coupon.fuse(c)
    web = box(0, (len(fits) - 1) * pitch, -1.5, 1.5, 0, 0.6)
    point = Part.Face(Part.makePolygon([V(-CAP / 2 + 0.5, -2.5, 0), V(-CAP / 2 - 3.5, 0, 0), V(-CAP / 2 + 0.5, 2.5, 0),
                                        V(-CAP / 2 + 0.5, -2.5, 0)])).extrude(V(0, 0, 0.6))
    coupon = coupon.fuse(web).fuse(point).removeSplitter()
    coupon.exportStep(os.path.join(OUT, "fit-coupon.step"))
    stl(coupon, "fit-coupon.stl")

    # --- section drawing ---
    states = []
    for title, t in (("released", 0.0), ("latched, LED lit", TRAVEL_LOCK), ("full press", TRAVEL_FULL)):
        states.append((title, [(pcb, "#2e6b3e", "#1d4a2a"), (panel, "#3b3b3b", "#111111"), (body, "#8a8f98", "#4d5057"),
                               (moved(plunger, -t), "#5b6068", "#33363b"), (led, "#f0c419", "#a88505"),
                               (shroud, "#f4f1ea", "#7a756a"), (moved(cap_body, -t), "#c9c2b3", "#6f6a5e"),
                               (moved(cap_window, -t), "#ffd98a", "#b98a1e")]))
    section_svg(states, os.path.join(OUT, "section.svg"))
    states = []
    for title, t in (("rear: released (bonded)", 0.0), ("rear: latched (LIFT)", TRAVEL_LOCK), ("rear: full press", TRAVEL_FULL)):
        states.append((title, [(rpcb, "#2e6b3e", "#1d4a2a"), (rpanel, "#3b3b3b", "#111111"), (body, "#8a8f98", "#4d5057"),
                               (moved(plunger, -t), "#5b6068", "#33363b"), (moved(rcap, -t), "#55524c", "#222222")]))
    section_svg(states, os.path.join(OUT, "section-rear.svg"), h=32.0)

    say("RESULT: " + ("all checks passed" if ok else "CHECKS FAILED"))
    with open(os.path.join(OUT, "checks.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    return 0 if ok else 1


rc = main()
if rc:
    sys.exit(rc)
