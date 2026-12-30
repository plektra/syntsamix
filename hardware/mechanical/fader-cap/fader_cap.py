# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Printed fader cap for the 60 mm faders (decisions 253, 255): small, and clear of the panel.

Run with FreeCAD's command line (FreeCAD 1.x):

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd fader_cap.py

Writes, next to this file: fader-cap.FCStd (assembly with the fader, lever, board and panel as
reference solids), STEP and STL files in print orientation, section.svg (cuts along and across the
travel) and checks.txt (gaps, walls and grip).

The slot is shallower than the lever is tall, so the lever's tip stops in the slot's ceiling and
the cap floats above the panel; a bought cap with a deeper slot goes down until it rubs the panel.

Axes: x across the card (the lever is 1.2 mm thick this way), y along the travel, z up from the
board's top face; the origin is the lever's centre on the board.

Every value is a parameter below. FACT = from a datasheet or a project document; ASSUMED = not
verified, measure a sample; DESIGN = chosen here, free to change.
"""
import math
import os
import sys

import FreeCAD as App
import Part
import MeshPart
from FreeCAD import Vector as V

OUT = os.path.dirname(os.path.abspath(__file__))

# --- FACT: docs/MECHANICAL.md, Panel stack (decisions 107, 255) ---
PCB_TO_PANEL = 10.0     # board top to panel underside
PANEL_T = 1.6           # FR4 panel
SLOT_W, SLOT_L = 3.0, 66.0      # panel slot for the lever
SCREW_Y = 35.5          # M2 fader screws, from the travel's centre
HEAD_D, HEAD_H, SCREW_D = 3.8, 1.2, 2.4     # countersunk M2, flush: head and clearance hole (standard sizes, check the bought screws)

# --- FACT: Same Sky PTNS2-6015M-B10 (decision 253; docs/parts.csv SX-POT-019, datasheet rev. 1.0) ---
BODY_L, BODY_W, BODY_H = 75.0, 9.0, 6.5     # fader body; its top is BODY_H above the board
LEVER_L = 15.0          # lever above the body
LEVER_T = 1.2           # lever thickness, across the card
TANG_W = 4.0            # lever width along the travel over its top TANG_L
TANG_L = 10.0
SHOULDER_W = 5.0        # lever width below the tang
TRAVEL = 60.0

# --- DESIGN: cap ---
GAP = 1.2               # cap underside above the panel
CAP_W = 8.0             # across the card, at the base
CAP_L = 11.0            # along the travel, at the base
TOP_T = 2.0             # material over the lever's tip
TOP_L = 7.0             # along the travel, at the top
BAND = 2.5              # straight band at the foot of the two finger faces
DISH_SAG = 0.5          # how far the finger faces are hollowed
SIDE_TAPER = math.radians(2.0)  # the two side faces lean in
EDGE = 0.4              # outer edge radius (not on the base, which lies on the bed)
FIT_T = 0.05            # slot oversize per side across the lever's thickness; settle with the fit coupon
FIT_W = 0.10            # slot oversize per side along the lever's width
LEAD = 0.4              # lead-in chamfer at the slot's mouth
LINE_W, LINE_D = 1.2, 0.6       # indicator line across the top, square to the travel
MIN_WALL = 1.2          # thinnest wall allowed around the slot (three 0.4 mm lines)

# --- derived ---
PANEL_Z0 = PCB_TO_PANEL
PANEL_Z1 = PCB_TO_PANEL + PANEL_T
TIP_Z = BODY_H + LEVER_L                    # lever tip above the board
SHOULDER_Z = TIP_Z - TANG_L
CAP_Z0 = PANEL_Z1 + GAP                     # cap underside
SLOT_DEPTH = TIP_Z - CAP_Z0                 # the tip stops in the slot's ceiling
CAP_H = SLOT_DEPTH + TOP_T
CAP_Z1 = CAP_Z0 + CAP_H

LOG = []


def say(line):
    """FreeCAD's command line swallows print(): log to its console and to checks.txt."""
    LOG.append(line)
    App.Console.PrintMessage(line + "\n")


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def make_cap(fit_t=FIT_T, fit_w=FIT_W):
    """Returns (whole cap, body without the line, line inlay), z = 0 at the cap's underside."""
    h = CAP_H
    y0, yt = CAP_L / 2, TOP_L / 2
    # finger face: straight band, then an arc hollowed by DISH_SAG to the top
    cy, cz = yt - y0, h - BAND
    c = math.hypot(cy, cz)
    my, mz = (y0 + yt) / 2 - DISH_SAG * cz / c, (BAND + h) / 2 + DISH_SAG * cy / c

    def P(y, z):
        return V(0, y, z)

    edges = [Part.makeLine(P(-y0, 0), P(y0, 0)), Part.makeLine(P(y0, 0), P(y0, BAND)),
             Part.Arc(P(y0, BAND), P(my, mz), P(yt, h)).toShape(), Part.makeLine(P(yt, h), P(-yt, h)),
             Part.Arc(P(-yt, h), P(-my, mz), P(-y0, BAND)).toShape(), Part.makeLine(P(-y0, BAND), P(-y0, 0))]
    body = Part.Face(Part.Wire(edges)).extrude(V(CAP_W + 2, 0, 0))
    body.translate(V(-CAP_W / 2 - 1, 0, 0))
    x0, xt = CAP_W / 2, CAP_W / 2 - h * math.tan(SIDE_TAPER)
    side = Part.Face(Part.makePolygon([V(-x0, 0, 0), V(x0, 0, 0), V(xt, 0, h), V(-xt, 0, h), V(-x0, 0, 0)]))
    side = side.extrude(V(0, CAP_L + 2, 0))
    side.translate(V(0, -CAP_L / 2 - 1, 0))
    outer = body.common(side).removeSplitter()
    try:
        outer = outer.makeFillet(EDGE, [e for e in outer.Edges if e.BoundBox.ZMax > 0.01])
    except Exception:           # the fillet is cosmetic; keep the sharp shape if the kernel refuses it
        say("note: edge radius not applied")
    sx, sy = LEVER_T / 2 + fit_t, TANG_W / 2 + fit_w
    slot = box(-sx, sx, -sy, sy, -0.01, SLOT_DEPTH)
    mouth = Part.makeLoft([Part.makePolygon([V(-sx - LEAD, -sy - LEAD, 0), V(sx + LEAD, -sy - LEAD, 0), V(sx + LEAD, sy + LEAD, 0),
                                             V(-sx - LEAD, sy + LEAD, 0), V(-sx - LEAD, -sy - LEAD, 0)]),
                           Part.makePolygon([V(-sx, -sy, LEAD), V(sx, -sy, LEAD), V(sx, sy, LEAD), V(-sx, sy, LEAD), V(-sx, -sy, LEAD)])],
                          True)
    cap = outer.cut(slot).cut(mouth).removeSplitter()
    line_box = box(-CAP_W, CAP_W, -LINE_W / 2, LINE_W / 2, h - LINE_D, h + 1)
    line = cap.common(line_box).removeSplitter()
    body_only = cap.cut(line_box).removeSplitter()
    return cap, body_only, line


def make_refs(y=0.0):
    """Board, fader body, lever at travel position y (0 = centre) and the panel with its slot."""
    pcb = box(-10, 10, -42, 42, -1.6, 0)
    body = box(-BODY_W / 2, BODY_W / 2, -BODY_L / 2, BODY_L / 2, 0, BODY_H)
    lever = box(-LEVER_T / 2, LEVER_T / 2, -SHOULDER_W / 2, SHOULDER_W / 2, BODY_H, SHOULDER_Z).fuse(
        box(-LEVER_T / 2, LEVER_T / 2, -TANG_W / 2, TANG_W / 2, SHOULDER_Z, TIP_Z))
    lever.translate(V(0, y, 0))
    panel = box(-10, 10, -42, 42, PANEL_Z0, PANEL_Z1).cut(box(-SLOT_W / 2, SLOT_W / 2, -SLOT_L / 2, SLOT_L / 2, PANEL_Z0 - 1, PANEL_Z1 + 1))
    return pcb, body, lever, panel


def make_screws():
    """The two countersunk fader screws, heads flush with the panel's top."""
    out = None
    for y in (-SCREW_Y, SCREW_Y):
        s = Part.makeCone(1.0, HEAD_D / 2, HEAD_H, V(0, y, PANEL_Z1 - HEAD_H)).fuse(Part.makeCylinder(1.0, PANEL_Z1 - BODY_H, V(0, y, BODY_H)))
        out = s if out is None else out.fuse(s)
    return out


def placed(s, y=0.0):
    c = s.copy()
    c.translate(V(0, y, CAP_Z0))
    return c


def stl(shape, name):
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.2, Relative=False)
    mesh.write(os.path.join(OUT, name))


def half_size_at(shape, z, axis):
    """Half size of the cap's outline along x or y in a thin slice at height z."""
    bb = shape.common(box(-50, 50, -50, 50, z - 0.01, z + 0.01)).BoundBox
    return bb.XMax if axis == "x" else bb.YMax


def section_svg(views, path):
    """One cut per view: (title, plane normal 'x' or 'y', [(shape, fill, stroke), ...])."""
    sc, w, h, gap = 22.0, 20.0, 25.0, 2.0
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {(w + gap) * len(views) * sc:.0f} {(h + 3) * sc:.0f}" '
         f'font-family="Helvetica, Arial, sans-serif" font-size="{0.75 * sc:.1f}">', '<rect width="100%" height="100%" fill="#ffffff"/>']
    for i, (title, normal, parts) in enumerate(views):
        ox = (i * (w + gap) + w / 2) * sc
        oy = (h - 0.5) * sc
        o.append(f'<text x="{ox - (w / 2 - 0.5) * sc:.1f}" y="{1.3 * sc:.1f}" fill="#222">{title}</text>')
        clip = box(-50, 50, -9, 9, -5, 40) if normal == "x" else box(-9, 9, -50, 50, -5, 40)
        for shape, fill, stroke in parts:
            d = []
            for wire in shape.common(clip).slice(V(1, 0, 0) if normal == "x" else V(0, 1, 0), 0.0):
                pts = wire.discretize(Deflection=0.01)
                d.append("M" + " L".join(f"{ox + (p.y if normal == 'x' else p.x) * sc:.1f} {oy - p.z * sc:.1f}" for p in pts) + " Z")
            if d:
                o.append(f'<path d="{" ".join(d)}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="1"/>')
    o.append('</svg>')
    with open(path, "w") as f:
        f.write("\n".join(o))


def main():
    cap, cap_body, cap_line = make_cap()
    pcb, body, lever, panel = make_refs()
    ok = True

    say(f"cap {CAP_W:.1f} (across) x {CAP_L:.1f} (along the travel) x {CAP_H:.1f} mm tall; top {TOP_L:.1f} mm long")
    say(f"slot {LEVER_T + 2 * FIT_T:.2f} x {TANG_W + 2 * FIT_W:.2f} x {SLOT_DEPTH:.1f} deep; lever tip {TIP_Z - PANEL_Z1:.1f} mm above the panel")
    say(f"cap underside {GAP:.1f} mm above the panel, top {CAP_Z1 - PANEL_Z1:.1f} mm above it; grip on the lever {SLOT_DEPTH:.1f} mm")

    # the lever must stop in the ceiling, not on its shoulder
    if SLOT_DEPTH > TANG_L:
        ok = False
        say(f"FAIL: the slot ({SLOT_DEPTH:.1f}) is deeper than the 4 mm tang is long ({TANG_L}); the cap would sit on the shoulder")
    say(f"shoulder (lever widens to {SHOULDER_W} mm) {CAP_Z0 - SHOULDER_Z:.1f} mm below the cap's underside")

    # walls around the slot, at the mouth and at the ceiling
    for name, z in (("slot mouth", LEAD + 0.02), ("slot ceiling", SLOT_DEPTH)):
        wx = half_size_at(cap, z, "x") - (LEVER_T / 2 + FIT_T)
        wy = half_size_at(cap, z, "y") - (TANG_W / 2 + FIT_W)
        say(f"wall at the {name}: {wx:.2f} mm across, {wy:.2f} mm along the travel")
        if min(wx, wy) < MIN_WALL:
            ok = False
            say(f"FAIL: wall under {MIN_WALL} mm at the {name}")

    # collisions at the travel's centre and both ends
    screws = make_screws()
    for name, y in (("travel centre", 0.0), ("front end", -TRAVEL / 2), ("rear end", TRAVEL / 2)):
        c = placed(cap, y)
        _, _, lev, _ = make_refs(y)
        row = []
        for fname, f in (("panel", panel), ("lever", lev), ("screws", screws)):
            vol = c.common(f).Volume
            if vol > 1e-6:
                ok = False
            row.append(f"{fname} {'COLLIDES' if vol > 1e-6 else f'{c.distToShape(f)[0]:.2f}'}")
        # the wide part of the lever runs in the slot (its step lies inside the panel); the rounded slot end costs a little more
        r = SLOT_W / 2
        width = SHOULDER_W if SHOULDER_Z > PANEL_Z0 else TANG_W
        end_gap = SLOT_L / 2 - abs(y) - width / 2 - (r - math.sqrt(r * r - (LEVER_T / 2) ** 2))
        if end_gap < 0.3:
            ok = False
            say(f"FAIL: lever within 0.3 mm of the slot's end ({name})")
        say(f"{name:13s}: gaps: " + ", ".join(row) + f"; lever to the slot's end {end_gap:.2f} mm")
    say(f"panel left between slot and countersink, top face: {SCREW_Y - HEAD_D / 2 - SLOT_L / 2:.2f} mm")
    say(f"lever to the slot's sides: {(SLOT_W - LEVER_T) / 2:.2f} mm")
    cover = CAP_W / 2 - SLOT_W / 2
    say(f"the cap covers the panel slot's width with {cover:.2f} mm to spare per side")
    if cover <= 0:
        ok = False
    for s, n in ((cap, "cap"), (cap_body, "cap body"), (cap_line, "line inlay")):
        if not s.isValid() or len(s.Solids) != 1:
            ok = False
            say(f"{n}: not one valid solid ({len(s.Solids)} solids)")

    # --- FreeCAD document: assembly at the travel's centre ---
    doc = App.newDocument("fader_cap")
    for name, shape in (("Cap_one_piece", placed(cap)), ("Cap_2mat_body", placed(cap_body)), ("Cap_2mat_line", placed(cap_line)),
                        ("Ref_board", pcb), ("Ref_fader_body", body), ("Ref_lever", lever), ("Ref_panel", panel), ("Ref_screws", make_screws())):
        doc.addObject("Part::Feature", name).Shape = shape
    doc.recompute()
    fcstd = os.path.join(OUT, "fader-cap.FCStd")
    if os.path.exists(fcstd):
        os.remove(fcstd)            # otherwise FreeCAD leaves a dated .FCBak beside it
    doc.saveAs(fcstd)

    # --- print files: upright, the underside on the bed (the slot's 1.3 mm ceiling bridges) ---
    cap.exportStep(os.path.join(OUT, "cap-one-piece.step"))
    Part.makeCompound([cap_body, cap_line]).exportStep(os.path.join(OUT, "cap-two-material.step"))
    stl(cap, "cap-one-piece.stl")
    stl(cap_body, "cap-two-material-body.stl")
    stl(cap_line, "cap-two-material-line.stl")

    # --- fit coupon: five caps, slot oversize across the lever's thickness 0.00 to 0.20 mm per side, pointed end = tightest ---
    fits = [0.00, 0.05, 0.10, 0.15, 0.20]
    pitch = CAP_W + 2.0
    coupon = None
    for i, fit in enumerate(fits):
        c = make_cap(fit_t=fit)[0]
        c.translate(V(i * pitch, 0, 0))
        coupon = c if coupon is None else coupon.fuse(c)
    web = box(0, (len(fits) - 1) * pitch, CAP_L / 2 - 2.0, CAP_L / 2 - 0.2, 0, 0.6)
    point = Part.Face(Part.makePolygon([V(-CAP_W / 2 + 0.5, CAP_L / 2 - 3.6, 0), V(-CAP_W / 2 - 3.5, CAP_L / 2 - 1.1, 0),
                                        V(-CAP_W / 2 + 0.5, CAP_L / 2 + 1.4 - 2.0, 0), V(-CAP_W / 2 + 0.5, CAP_L / 2 - 3.6, 0)])).extrude(V(0, 0, 0.6))
    coupon = coupon.fuse(web).fuse(point).removeSplitter()
    coupon.exportStep(os.path.join(OUT, "fit-coupon.step"))
    stl(coupon, "fit-coupon.stl")

    # --- section drawing ---
    refs = [(pcb, "#2e6b3e", "#1d4a2a"), (panel, "#3b3b3b", "#111111"), (body, "#8a8f98", "#4d5057"), (lever, "#c8ccd2", "#33363b")]
    capc = [(placed(cap_body), "#c9c2b3", "#6f6a5e"), (placed(cap_line), "#ffffff", "#6f6a5e")]
    section_svg([("along the travel", "x", refs + capc), ("across the card", "y", refs + capc)], os.path.join(OUT, "section.svg"))

    say("RESULT: " + ("all checks passed" if ok else "CHECKS FAILED"))
    with open(os.path.join(OUT, "checks.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    return 0 if ok else 1


rc = main()
if rc:
    sys.exit(rc)
