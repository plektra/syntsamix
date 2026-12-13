# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel strip panel art, option B (the user, 2026-12-04): the signal flow marked on the section lines, a ladder
glyph at the filter, a technical synth look, white legend print on black FR4 only (no added cost: no gold, no copper
art, no colour print, one panel design for every channel). Mock-ups beside the current style (build/panel-art.html).

Positions come from panel_render.py (decision 205) and are not changed here; only the printed art differs.
B1: hairline section lines with the stage name set into a gap and a flow arrow toward the operator.
B2: reversed stage bars (white bar, the name knocked out of it) with a knocked-out flow arrow.
Both: a printed arc under each pot scale with long and short ticks, condensed legend type.
Usage: python3 panel_art.py
"""
import math, os
import panel_render as pr

# stage headers: (d of the line, name); INPUT gets its own header between the TRIM row and the rear rail
STAGES = [(314.5, "INPUT"), (288.0, "FILTER"), (188.6, "SENDS"), (134.3, "BUS"), (115.6, "LEVEL")]
BAR = 2.4          # header bar height, mm (fits every gap with at least about 1.2 mm to the nearest part or legend)
TAG = 1.75         # header type height (cap height about 1.25 mm; the maker's minimum is about 1 mm, to check)


def Y(d):
    return pr.PL - (d + pr.OFF_D) + 8


def ladder(x, y, ink, w=3.4, h=1.3):
    """Four-pole ladder glyph: two rails and four rungs, left edge at x, centred on y."""
    o = [f'<path d="M{x:.2f} {y - h / 2:.2f}h{w}M{x:.2f} {y + h / 2:.2f}h{w}" stroke="{ink}" stroke-width="0.22" fill="none"/>']
    for k in range(4):
        xr = x + 0.35 + k * (w - 0.7) / 3
        o.append(f'<path d="M{xr:.2f} {y - h / 2:.2f}v{h}" stroke="{ink}" stroke-width="0.22"/>')
    return "".join(o)


def knee(x, y, ink, w=3.4, h=1.3):
    """Compressor glyph: the transfer curve, rising at 1:1 to a knee, then flat; left edge at x, centred on y."""
    return (f'<path d="M{x:.2f} {y + h / 2:.2f}L{x + 1.5:.2f} {y - h / 2 + 0.45:.2f}Q{x + 1.9:.2f} {y - h / 2 + 0.1:.2f} '
            f'{x + 2.4:.2f} {y - h / 2 + 0.05:.2f}L{x + w:.2f} {y - h / 2:.2f}" stroke="{ink}" stroke-width="0.22" fill="none"/>')


GLYPHS = {"FILTER": ladder, "COMPRESSOR": knee}
UP = {"SIDECHAIN"}       # the sidechain drives the compressor behind it: its arrow points to the rear


def arrow(x, y, ink, up=False):
    """Flow arrow pointing to the front (down in the drawing), or to the rear, centred on (x, y)."""
    if up:
        return f'<path d="M{x - 0.9:.2f} {y + 0.55:.2f}h1.8l-0.9 -1.1z" fill="{ink}"/>'
    return f'<path d="M{x - 0.9:.2f} {y - 0.55:.2f}h1.8l-0.9 1.1z" fill="{ink}"/>'


def header(x0, d, name, style, pw=pr.PW):
    y = Y(d)
    o = []
    tw = len(name) * TAG * 0.64 + (len(name) - 1) * 0.28      # condensed caps with 0.28 mm tracking
    g = GLYPHS.get(name)
    glyph = 4.2 if g else 0.0
    up = name in UP
    if style == "B1":
        gap = (x0 + 2.0, x0 + 3.0 + tw + glyph + 0.8)
        o.append(f'<path d="M{gap[1]:.2f} {y}H{x0 + pw - 4.2}" class="artline"/>')
        o.append(f'<text x="{x0 + 2.6}" y="{y + TAG * 0.36:.2f}" class="tag">{name}</text>')
        if g:
            o.append(g(x0 + 2.9 + tw + 0.5, y, "#f4f4f4"))
        o.append(arrow(x0 + pw - 2.9, y, "#f4f4f4", up))
    else:
        o.append(f'<rect x="{x0 + 1.6}" y="{y - BAR / 2:.2f}" width="{pw - 3.2}" height="{BAR}" rx="0.25" fill="#f4f4f4"/>')
        o.append(f'<text x="{x0 + 2.6}" y="{y + TAG * 0.36:.2f}" class="tag ko">{name}</text>')
        if g:
            o.append(g(x0 + 2.9 + tw + 0.5, y, "#131313", h=1.2))
        o.append(arrow(x0 + pw - 3.1, y, "#131313", up))
    return "".join(o)



# Knob colour by section (proposed 2026-12-04; the user: "the cutoff should be red"): Thonk 1900h / Mini MXR colour
# names, drawn as approximate shades; any pot not listed is Black. Shades kept apart from the LED colours.
KNOB_COLOUR = {"Dark Red": "#7d1d1d", "Dark Blue": "#22386e", "Mustard": "#b48a2a", "Forest": "#2d5236"}
KNOBS = {"CUTOFF": "Dark Red",
         "AUX 1": "Dark Blue", "AUX 2": "Dark Blue", "SEND 1": "Dark Blue", "SEND 2": "Dark Blue",
         "RETURN 1": "Dark Blue", "RETURN 2": "Dark Blue",
         "AMOUNT": "Mustard", "RELEASE": "Mustard", "MIX": "Mustard",
         "SC LPF": "Forest", "THRESHOLD": "Forest", "DECAY": "Forest", "DEPTH": "Forest"}


def shade(hexc, f):
    """Mix a #rrggbb colour toward white (f > 0) or black (f < 0)."""
    c = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    c = [round(v + (255 - v) * f) if f > 0 else round(v * (1 + f)) for v in c]
    return "#" + "".join(f"{v:02x}" for v in c)


def knob_top(x, y, dia, colour="Black"):
    """A knob seen from above, after Thonk's photos: Davies 1900h (12 mm: skirt, fine grip ridges, flat top, white
    line from the centre over the skirt) or, from 19 mm, the Mini MXR (same parts, coarser flutes)."""
    base = KNOB_COLOUR.get(colour, "#262626")
    r = dia / 2
    mxr = dia >= 19
    rb, rt = r * (0.84 if mxr else 0.80), r * (0.64 if mxr else 0.60)   # grip body, flat top
    rib = "0.9 0.75" if mxr else "0.32 0.32"
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{shade(base, -0.45)}" stroke="#000" stroke-width="0.2"/>'
            f'<circle cx="{x}" cy="{y}" r="{rb}" fill="{base}"/>'
            f'<circle cx="{x}" cy="{y}" r="{(rb + rt) / 2:.3f}" fill="none" stroke="{shade(base, -0.55)}" '
            f'stroke-width="{rb - rt - 0.25:.3f}" stroke-dasharray="{rib}"/>'
            f'<circle cx="{x}" cy="{y}" r="{rt}" fill="{shade(base, 0.10)}" stroke="{shade(base, 0.28)}" stroke-width="0.15"/>'
            f'<path d="M{x} {y - r * 0.12:.3f}V{y - r + 0.25:.3f}" stroke="#f2f2f2" stroke-width="{0.75 if mxr else 0.6}" '
            f'stroke-linecap="round"/>')


CAP_COLOUR = {"Black": "#202020", "Grey": "#8a8d8f", "White": "#e9e9e6"}


def fader_cap(x, y, colour="Grey"):
    """Thonk's Sifam Sleek slider cap seen from above (7.9 mm across, 10.1 mm along the travel, 12.15 mm tall; for a
    4 x 1.2 mm arm; the Bourns PTA DP lever is 4.0 x 0.9 mm): body, flat top and a line across the middle."""
    base = CAP_COLOUR[colour]
    w, l = 7.9, 10.1
    line = "#111" if colour != "Black" else "#f2f2f2"
    return (f'<rect x="{x - w / 2:.2f}" y="{y - l / 2:.2f}" width="{w}" height="{l}" rx="1.6" fill="{shade(base, -0.35)}" '
            f'stroke="#000" stroke-width="0.2"/>'
            f'<rect x="{x - w / 2 + 0.9:.2f}" y="{y - l / 2 + 0.9:.2f}" width="{w - 1.8:.2f}" height="{l - 1.8:.2f}" rx="1.1" '
            f'fill="{base}" stroke="{shade(base, 0.25)}" stroke-width="0.15"/>'
            f'<path d="M{x - w / 2 + 0.9:.2f} {y}h{w - 1.8:.2f}" stroke="{line}" stroke-width="0.45"/>')


def knob(x, y, dia, name, marks, dy=None, ticks=None):
    """Pot with a printed arc, long ticks at the numbered marks and short ones between; ticks (rotation fractions)
    replaces the evenly spaced ones where the pot's law is not linear (CV AMT)."""
    r = dia / 2
    o = [knob_top(x, y, dia, KNOBS.get(name, "Black"))]
    ra = r + 0.75
    a0, a1 = math.radians(-150), math.radians(150)
    o.append(f'<path d="M{x + ra * math.sin(a0):.2f} {y - ra * math.cos(a0):.2f}A{ra} {ra} 0 1 1 '
             f'{x + ra * math.sin(a1):.2f} {y - ra * math.cos(a1):.2f}" class="arc"/>')
    n = 10 if all(abs(f * 10 - round(f * 10)) < 1e-6 for f, _ in marks) else 8
    major = {round(f, 4) for f, _ in marks}
    for f in ticks or [k / n for k in range(n + 1)]:
        t = math.radians(-150 + 300 * f); s, c = math.sin(t), math.cos(t)
        r2 = r + (1.95 if round(f, 4) in major else 1.35)
        o.append(f'<path d="M{x + ra * s:.2f} {y - ra * c:.2f}L{x + r2 * s:.2f} {y - r2 * c:.2f}" class="tick"/>')
    for f, text in marks:
        t = math.radians(-150 + 300 * f); s, c = math.sin(t), math.cos(t)
        anchor = "middle" if abs(s) < 0.3 else ("end" if s < 0 else "start")
        o.append(f'<text x="{x + (r + 2.7) * s:.2f}" y="{y - (r + 3.0) * c + 0.65:.2f}" class="sca" text-anchor="{anchor}">{text}</text>')
    o.append(f'<text x="{x}" y="{y + (dy if dy is not None else r + pr.master.ROW_DY - 6.0)}" class="lega" text-anchor="middle">{name}</text>')
    return "".join(o)


def strip(x0, style, title):
    """One channel strip in the given art style; base parts as panel_render.strip."""
    X = lambda u: x0 + u + pr.OFF_U
    o = [f'<g><text x="{x0 + pr.PW / 2}" y="4.5" class="cap" text-anchor="middle">{title}</text>',
         f'<rect x="{x0}" y="8" width="{pr.PW}" height="{pr.PL}" class="panel"/>']
    for y in (8, 8 + pr.PL - 20):
        o.append(f'<rect x="{x0}" y="{y}" width="{pr.PW}" height="20" class="rail"/>')
    for y in (8 + 10, 8 + pr.PL - 10):
        o.append(f'<circle cx="{x0 + pr.PW / 2}" cy="{y}" r="2.6" class="screw"/>')
    for d, name in STAGES:
        o.append(header(x0, d, name, style))
    ty = 8 + pr.PL - pr.TAPE[1]
    o.append(f'<rect x="{x0 + 2}" y="{ty}" width="{pr.PW - 4}" height="{pr.TAPE[1] - pr.TAPE[0]}" rx="0.8" class="tape"/>')
    for name, row, u, kind, arg in pr.CONTROLS:
        x, y = X(u), Y(pr.ROW[row])
        if kind == "pot":
            o.append(knob(x, y, arg, name, pr.SCALES[name], pr.LABEL_DY.get(name), pr.TICKS.get(name)))
        elif kind == "button":
            c = pr.master.CAP
            o.append(f'<rect x="{x - c / 2}" y="{y - c / 2}" width="{c}" height="{c}" rx="1.4" fill="{pr.LED[arg]}" class="capbtn"/>')
            o.append(f'<text x="{x}" y="{y + pr.master.button_dy(pr.ROW[row], pr.POT_ROWS)}" class="lega" text-anchor="middle">{name}</text>')
        else:
            o.append(f'<circle cx="{x}" cy="{y}" r="4" class="nut"/><circle cx="{x}" cy="{y}" r="1.8" class="hole"/>')
            o.append(f'<text x="{x}" y="{y + 7.5}" class="lega" text-anchor="middle">{name}</text>')
    # CV IN to CV OUT: the cutoff CV passes through, drawn as a short arrow between the jacks
    yj = Y(pr.ROW["JACKS"])
    o.append(f'<path d="M{X(pr.CEN - 2.6):.2f} {yj}H{X(pr.CEN + 2.0):.2f}" class="artline"/>'
             f'<path d="M{X(pr.CEN + 1.6):.2f} {yj - 0.6:.2f}l1.0 0.6l-1.0 0.6z" fill="#f4f4f4"/>')
    top = pr.FADER_D + 30
    mx = X(pr.METER_U)
    o.append(f'<rect x="{mx - 2.5}" y="{Y(top) - 3.5}" width="5" height="49" rx="0.6" class="bezel"/>')
    for i, (lab, col) in enumerate(pr.METER):
        y = Y(top - 6 * i)
        o.append(f'<rect x="{mx - 2}" y="{y - 2.25}" width="4" height="4.5" rx="0.4" fill="{pr.LED[col]}" opacity="0.92"/>')
        o.append(f'<text x="{mx + 3.4}" y="{y + 0.75}" class="sca">{lab}</text>')
    fx = X(pr.FADER_U)
    o.append(f'<rect x="{fx - 2.25}" y="{Y(pr.FADER_D) - 32.5}" width="4.5" height="65" rx="1" class="slotf"/>')
    # fader scale: a printed rail beside the slot, long ticks at the numbered marks, 0 dB longest
    o.append(f'<path d="M{fx - 3.4} {Y(pr.FADER_D - 30)}V{Y(pr.FADER_D + 30)}" class="tick"/>')
    for lab, pc in pr.FADER:
        y = Y(pr.FADER_D - 30 + 0.6 * pc)
        o.append(f'<path d="M{fx - 3.4} {y}h{-2.6 if lab == "0" else -1.5}" class="tick"/><text x="{fx - 6.6}" y="{y + 0.75}" class="sca" text-anchor="end">{lab}</text>')
    y0 = Y(pr.FADER_D - 30 + 0.6 * 75)
    o.append(fader_cap(fx, y0, "Grey"))
    o.append("</g>")
    return "\n".join(o)


M = pr.master
# master stage headers: COMPRESSOR level with the channels' INPUT header, AUX and MASTER on the channels' AUX lines
M_STAGES = [(314.5, "COMPRESSOR"), (M.SC_LINE, "SIDECHAIN"), (pr.LINES[2], "AUX"), (pr.LINES[1], "MASTER")]


def master_strip(x0, style, title=""):
    """The master section draft (panel_draft.svg) in the given art style; positions from panel_draft.py."""
    aux_hi, aux_lo = pr.LINES[2] - M.AUX_HI_DY, pr.LINES[1] + M.AUX_LO_DY
    o = [f'<g><text x="{x0 + M.PW / 2}" y="4.5" class="cap" text-anchor="middle">{title}</text>',
         f'<rect x="{x0}" y="8" width="{M.PW}" height="{pr.PL}" class="panel"/>']
    for y in (8, 8 + pr.PL - 20):
        o.append(f'<rect x="{x0}" y="{y}" width="{M.PW}" height="20" class="rail"/>')
        for sx in (17.4, M.PW - 17.4):
            o.append(f'<circle cx="{x0 + sx}" cy="{y + 10}" r="2.6" class="screw"/>')
    for d, name in M_STAGES:
        o.append(header(x0, d, name, style, M.PW))
    ctrl = M.controls(aux_hi, aux_lo)
    pot_rows = {c[2] for c in ctrl if c[3] == "pot"}
    for name, cx, d, kind, arg in ctrl:
        x, y = x0 + cx, Y(d)
        if kind == "pot":
            o.append(knob(x, y, arg, name, M.SCALES[name], M.LABEL_DY.get(name)))
        elif kind == "button":
            c = M.CAP
            o.append(f'<rect x="{x - c / 2}" y="{y - c / 2}" width="{c}" height="{c}" rx="1.4" fill="{M.LED[arg]}" class="capbtn"/>')
            o.append(f'<text x="{x}" y="{y + M.button_dy(d, pot_rows)}" class="lega" text-anchor="middle">{name}</text>')
        elif kind == "jack63":
            o.append(f'<circle cx="{x}" cy="{y}" r="6.5" class="nut"/><circle cx="{x}" cy="{y}" r="3.2" class="hole"/>')
            o.append(f'<text x="{x}" y="{y + 10}" class="lega" text-anchor="middle">{name}</text>')
        else:
            o.append(f'<rect x="{x - 2.5}" y="{y - 2.75}" width="5" height="5.5" rx="0.6" class="bezel"/>'
                     f'<rect x="{x - 2}" y="{y - 2.25}" width="4" height="4.5" rx="0.4" fill="{M.LED[arg]}" opacity="0.92"/>')
            o.append(f'<text x="{x}" y="{y + 6.2}" class="lega" text-anchor="middle">{name}</text>')
    gx = x0 + M.GR_X
    o.append(f'<rect x="{gx - 2.5}" y="{Y(M.GR_TOP) - 3.5}" width="5" height="31" rx="0.6" class="bezel"/>')
    for i, lab in enumerate(M.GR):
        y = Y(M.GR_TOP - 6 * i)
        o.append(f'<rect x="{gx - 2}" y="{y - 2.25}" width="4" height="4.5" rx="0.4" fill="{M.LED["yellow"]}" opacity="0.92"/>')
        o.append(f'<text x="{gx - 3.4}" y="{y + 0.75}" class="sca" text-anchor="end">{lab}</text>')
    o.append(f'<text x="{gx}" y="{Y(M.GR_TOP - 24) + 6.6}" class="sca" text-anchor="middle">GR dB</text>')
    for side, mx in zip("LR", M.METER_X):
        o.append(f'<rect x="{x0 + mx - 2.5}" y="{Y(M.METER_TOP) - 3.5}" width="5" height="73" rx="0.6" class="bezel"/>')
        for i, (lab, col) in enumerate(M.METER):
            y = Y(M.METER_TOP - 6 * i)
            o.append(f'<rect x="{x0 + mx - 2}" y="{y - 2.25}" width="4" height="4.5" rx="0.4" fill="{M.LED[col]}" opacity="0.92"/>')
            if side == "R":
                o.append(f'<text x="{x0 + mx + 3.4}" y="{y + 0.75}" class="sca">{lab}</text>')
        o.append(f'<text x="{x0 + mx}" y="{Y(M.METER_TOP - 66) + 6.4}" class="sca" text-anchor="middle">{side}</text>')
    fx = x0 + M.FADER_X
    o.append(f'<rect x="{fx - 2.25}" y="{Y(M.FADER_D) - 32.5}" width="4.5" height="65" rx="1" class="slotf"/>')
    o.append(f'<path d="M{fx - 3.4} {Y(M.FADER_D - 30)}V{Y(M.FADER_D + 30)}" class="tick"/>')
    for lab, pc in M.FADER:
        y = Y(M.FADER_D - 30 + 0.6 * pc)
        o.append(f'<path d="M{fx - 3.4} {y}h{-2.6 if lab == "0" else -1.5}" class="tick"/><text x="{fx - 6.6}" y="{y + 0.75}" class="sca" text-anchor="end">{lab}</text>')
    y0 = Y(M.FADER_D - 30 + 0.6 * 75)
    o.append(fader_cap(fx, y0, "White"))
    o.append(f'<text x="{fx}" y="{Y(M.FADER_D) + 37.5}" class="lega" text-anchor="middle">MASTER</text>')
    o.append("</g>")
    return "\n".join(o)


CSS_EXTRA = """
.artline { stroke: #f4f4f4; stroke-width: 0.3; fill: none; }
.arc { stroke: #f4f4f4; stroke-width: 0.25; fill: none; }
.tag { fill: #f4f4f4; font: 700 1.75px var(--tech); letter-spacing: 0.28px; }
.tag.ko { fill: #131313; }
.lega { fill: #f4f4f4; font: 600 2.6px var(--tech); letter-spacing: 0.18px; }
.sca { fill: #f4f4f4; font: 500 2.0px var(--tech); }
"""


def page():
    svg = pr.strip(10, "current")
    svg += strip(60, "B1", "B1 · line and tag") + strip(95, "B1", "")
    svg += strip(145, "B2", "B2 · reversed bars") + strip(180, "B2", "")
    base = pr.PAGE
    css = base[base.index("<style>") + 7: base.index("</style>")]
    if '--tech' not in css:
        css = css.replace('--body: Inter,', '--tech: "Barlow Semi Condensed", "Arial Narrow", sans-serif; --body: Inter,')
    fonts = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600'
             '&family=Space+Grotesk:wght@500;600&family=Barlow+Semi+Condensed:wght@500;600;700&display=swap">')
    msvg = strip(10, "B1", "B1 · channel 4") + master_strip(45.2, "B1", "B1 · master section")
    msvg += strip(160, "B2", "B2 · channel 4") + master_strip(195.2, "B2", "B2 · master section")
    return (BODY.replace("__FONTS__", fonts).replace("__CSS__", css + CSS_EXTRA).replace("__SVG__", svg)
            .replace("__MSVG__", msvg))


BODY = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Channel Strip Panel Art, Option B</title>
__FONTS__
<style>__CSS__
.fig svg { min-width: 640px; }
.zoom svg { min-width: 520px; }
</style></head><body>
<main>
<header>
<h1>Channel strip panel art, option B</h1>
<p class="lede">The signal flow marked on the section lines, from the input at the rear to the level at the front, with a ladder glyph at the filter. White print on black only, so nothing is added to the cost; the positions of the controls are unchanged.</p>
</header>
<div class="fig">
<svg viewBox="0 0 225 372" role="img" aria-label="The current channel strip beside two strips each of variants B1 and B2">
__SVG__
</svg>
</div>
<p class="note">Left: the current drawing. Middle: B1, two strips side by side. Right: B2, two strips side by side, to show how the headers line up across neighbouring strips. Front edge at the bottom.</p>
<section class="zoom">
<h2>The filter section, closer</h2>
<div class="fig">
<svg viewBox="58 30 158 150" role="img" aria-label="Close view of the input and filter sections in B1 and B2">
__SVG__
</svg>
</div>
</section>
<section>
<h2>Master section</h2>
<p>The same art on the master draft, beside the last channel strip so the headers can be followed across: AUX and MASTER sit on the channels' SENDS and BUS lines, COMPRESSOR level with INPUT.</p>
<div class="fig" style="margin-top:12px">
<svg viewBox="0 0 305 372" role="img" aria-label="The last channel strip and the master section side by side, in B1 and in B2">
__MSVG__
</svg>
</div>
<ul style="margin-top:12px">
<li><strong>Stage headers:</strong> COMPRESSOR, SIDECHAIN, AUX and MASTER. The compressor header carries a knee glyph, the transfer curve rising to its knee and levelling off.</li>
<li><strong>SIDECHAIN points to the rear:</strong> the sidechain drives the compressor behind it; every other arrow follows the signal toward you.</li>
<li><strong>AUX rows moved 0.4 mm</strong> away from their lines, so the headers keep at least about 1.2 mm to the knob scales and legends. The master panel is still a draft and is not checked against its board.</li>
<li><strong>Meters, gain-reduction column and the master fader</strong> take the same condensed type and fader rail as the channels.</li>
</ul>
</section>
<section>
<h2>What changes</h2>
<ul>
<li><strong>Stage headers on the section lines.</strong> INPUT, FILTER, SENDS, BUS and LEVEL, in signal order from the rear rail to the front, each with an arrow pointing toward you. INPUT is new: a header between the TRIM row and the rear rail.</li>
<li><strong>Ladder glyph.</strong> Four rungs in the FILTER header, one per pole of the 24 dB/oct ladder.</li>
<li><strong>CV IN to CV OUT.</strong> A short arrow between the two jacks shows that the cutoff CV passes on to the next channel.</li>
<li><strong>Pot scales.</strong> A printed arc under each scale, long ticks at the numbered marks and short ones between, in the style of synth panels.</li>
<li><strong>Fader scale.</strong> A printed rail beside the slot, 0 dB the longest tick.</li>
<li><strong>Type.</strong> Barlow Semi Condensed, a free font (SIL Open Font License) that KiCad can put on the legend layer. It is narrower than the current type and reads well in capitals.</li>
</ul>
</section>
<section>
<h2>Limits</h2>
<ul>
<li><strong>Same panel on every channel.</strong> Each different panel design is a separate order at the PCB maker, so channel numbers are left off; tape or a small sticker covers them.</li>
<li><strong>Print fineness.</strong> The thinnest lines are 0.22 mm and the header type is 1.75 mm tall, above the maker's minimums of about 0.15 mm line and 1 mm text (to check on JLCPCB's capabilities page at layout). The letters knocked out of the B2 bars are the finest detail on the panel and the first thing to check on a sample.</li>
<li><strong>Clearances.</strong> Every header leaves at least about 1.2 mm to the nearest cap, jack nut, scale or legend.</li>
</ul>
</section>
</main>
</body></html>
"""

if __name__ == "__main__":
    os.makedirs(os.path.join(pr.HERE, "build"), exist_ok=True)
    out = os.path.join(pr.HERE, "build", "panel-art.html")
    open(out, "w").write(page())
    print(out)


def knob_sheet():
    """The proposed knobs at life size in mm (the page shows them enlarged), one per colour: SVG for a 130 x 34 viewBox."""
    items = [("CUTOFF", "Dark Red", 19, "Mini MXR"), ("TRIM, CV AMT, RES., PHONES", "Black", 12, "1900h"),
             ("SENDS, AUX", "Dark Blue", 12, "1900h"), ("COMPRESSOR", "Mustard", 12, "1900h"),
             ("SIDECHAIN", "Forest", 12, "1900h")]
    o = ['<rect x="0" y="0" width="172" height="34" fill="#131313"/>']
    for k, (use, colour, dia, part) in enumerate(items):
        cx = 13 + k * 26
        o.append(knob_top(cx, 14, dia, colour))
        o.append(f'<text x="{cx}" y="28" class="lega" text-anchor="middle" style="font-size:1.95px">{use}</text>')
        o.append(f'<text x="{cx}" y="31.4" class="sca" text-anchor="middle">{part}, {colour.lower()}, {dia} mm</text>')
    for k, (use, colour) in enumerate((("CHANNEL FADERS", "Grey"), ("MASTER FADER", "White"))):
        cx = 141 + k * 20
        o.append(fader_cap(cx, 14, colour))
        o.append(f'<text x="{cx}" y="28" class="lega" text-anchor="middle" style="font-size:1.95px">{use}</text>')
        o.append(f'<text x="{cx}" y="31.4" class="sca" text-anchor="middle">Sifam Sleek, {colour.lower()}</text>')
    return "\n".join(o)
