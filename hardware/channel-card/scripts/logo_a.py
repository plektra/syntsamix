# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""SYNTSAMIX logo, concept A "sliced" (chosen by the user, 2026-12-04), developed into print-ready outlines.

Same grid letters as logo_concepts.py, now built as filled outlines with shapely: each letter's centreline is
buffered to the stroke (square ends, round joins), the word is kerned, cut by four horizontal slots in its lower half
and slanted 12 degrees. Changes from the concept: optical kerning around T, Y, I and X; every stem reaches the
baseline (the concept's butt ends stopped short of the lowest stripe); cuts on an even 1.1-unit pitch, the slots
thickening and the bars thinning toward the bottom. Variants: with speed trails, and the SX monogram for small spaces.

Writes to build/: logo-a.html (development sheet), logo-a.svg, logo-a-trails.svg, logo-sx.svg (filled outlines,
one colour) and Logo_Syntsamix_<n>mm.kicad_mod (filled polygons on F.SilkS, holes split for KiCad).
Needs shapely: run with a Python that has it, e.g. a venv with `pip install shapely`.
Usage: python3 logo_a.py
"""
import math, os, uuid
from shapely.geometry import LineString, Polygon, MultiPolygon, box as rect
from shapely.ops import unary_union, split
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
SW = 2.4                     # stroke width, grid units (cap height 10.4 outside to outside)
TOP, BASE = 1 - SW / 2, 9 + SW / 2     # ink top and baseline: -0.2 and 10.2
SKEW = 12.0                  # degrees, leaning right
PITCH = 1.0                  # cut rhythm: four (slot, bar) pairs from 6.2 down to the baseline; the first slot
                             # starts where the S and Y middle bars end, so no hairline is left under them
SLOTS = [0.22, 0.34, 0.46, 0.58]       # slot heights, top to bottom; bars are PITCH minus the slot
Y0 = BASE - 4 * PITCH
GAP = 2.0
KERN = {("S", "Y"): -0.4, ("Y", "N"): -0.4, ("N", "T"): -0.8, ("T", "S"): -0.8, ("I", "X"): -0.4, ("S", "X"): -0.4}


def arc(cx, cy, r, a0, a1, n=24):
    """Quarter arcs and the like, screen angles (y down), from a0 to a1 degrees."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


ARCH = [(1, 9), (1, 3)] + arc(3, 3, 2, 180, 270)[1:]       # left leg up into the top-left corner
LETTERS = {   # width, centreline strokes (letter box 0..w, cap 1..9)
    "S": (8, [[(7, 1), (3, 1)] + arc(3, 3, 2, 270, 180)[1:] + arc(3, 3, 2, 180, 90)[1:] + [(5, 5)]
              + arc(5, 7, 2, -90, 0)[1:] + arc(5, 7, 2, 0, 90)[1:] + [(1, 9)]]),
    "Y": (8, [[(1, 1), (1, 3)] + arc(3, 3, 2, 180, 90)[1:] + [(5, 5)] + arc(5, 3, 2, 90, 0)[1:] + [(7, 1)],
              [(4, 5), (4, 9)]]),
    "N": (8, [ARCH + [(5, 1)] + arc(5, 3, 2, 270, 360)[1:] + [(7, 9)]]),
    "T": (8, [[(1, 1), (7, 1)], [(4, 1), (4, 9)]]),
    "A": (8, [ARCH + [(5, 1)] + arc(5, 3, 2, 270, 360)[1:] + [(7, 9)], [(1, 5), (7, 5)]]),   # crossbar level with the S and Y middle bars
    "M": (10, [ARCH + [(7, 1)] + arc(7, 3, 2, 270, 360)[1:] + [(9, 9)], [(5, 1), (5, 9)]]),
    "I": (2, [[(1, 1), (1, 9)]]),
    "X": (8, [[(0.1, -0.2), (7.9, 10.2)], [(7.9, -0.2), (0.1, 10.2)]]),   # runs past the box, clipped flat
}


def letters(text, kern=True):
    """Unslanted, uncut letter outlines and the advance of the word."""
    shapes, x, prev = [], 0.0, None
    for ch in text:
        if prev is not None:
            x += GAP + (KERN.get((prev, ch), 0.0) if kern else 0.0)
        w, strokes = LETTERS[ch]
        ink = unary_union([LineString(s).buffer(SW / 2, cap_style="square", join_style="round", quad_segs=12)
                           for s in strokes])
        shapes.append(affinity.translate(ink, x, 0))
        x += w
        prev = ch
    word = unary_union(shapes).intersection(rect(-10, TOP, x + 10, BASE))
    return word, x


def cuts(x0, x1):
    return unary_union([rect(x0, Y0 + i * PITCH, x1, Y0 + i * PITCH + t) for i, t in enumerate(SLOTS)])


def bars():
    """(top, bottom) of the four bars below the slots."""
    return [(Y0 + i * PITCH + t, Y0 + (i + 1) * PITCH) for i, t in enumerate(SLOTS)]


def build(text="SYNTSAMIX", trails=False, kern=True):
    word, adv = letters(text, kern)
    word = word.difference(cuts(-20, adv + 20))
    if trails:   # speed lines leading into the S, longer toward the bottom
        word = unary_union([word] + [rect(-0.2 - 2.5 * (i + 1) - 1.0, a, -0.2 - 1.0, b) for i, (a, b) in enumerate(bars())])
    word = unary_union([p for p in polys(word) if p.area > 0.05])     # drop specks the cuts leave on curves
    word = affinity.skew(word, xs=-SKEW, origin=(0, 0))      # y down: the top leans right
    minx, miny, maxx, maxy = word.bounds
    return affinity.translate(word, -minx, -miny)


def polys(g):
    return list(g.geoms) if isinstance(g, MultiPolygon) else [g]


def svg_path(g, s=1.0):
    d = []
    for p in polys(g):
        for ring in [p.exterior] + list(p.interiors):
            pts = list(ring.coords)
            d.append("M" + "L".join(f"{x * s:.3f} {y * s:.3f}" for x, y in pts[:-1]) + "Z")
    return "".join(d)


def svg(g, ink="#f4f4f4", bg="#131313", pad=1.5, label="SYNTSAMIX logo"):
    minx, miny, maxx, maxy = g.bounds
    w, h = maxx + 2 * pad, maxy + 2 * pad
    back = f'<rect x="{-pad}" y="{-pad}" width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg viewBox="{-pad} {-pad} {w:.2f} {h:.2f}" role="img" aria-label="{label}">{back}'
            f'<path d="{svg_path(g)}" fill="{ink}" fill-rule="evenodd"/></svg>')


def svg_file(g, length_mm):
    """A standalone one-colour outline SVG at print size (mm)."""
    minx, miny, maxx, maxy = g.bounds
    s = length_mm / maxx
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{maxx * s:.3f}mm" height="{maxy * s:.3f}mm" '
            f'viewBox="0 0 {maxx * s:.3f} {maxy * s:.3f}"><path d="{svg_path(g, s)}" fill="#000" fill-rule="evenodd"/></svg>\n')


def holeless(g):
    """Split every polygon with holes by a vertical line through each hole, until none has one (KiCad fp_poly)."""
    out, todo = [], polys(g)
    while todo:
        p = todo.pop()
        if not p.interiors:
            out.append(p)
            continue
        hx = Polygon(p.interiors[0]).centroid.x
        minx, miny, maxx, maxy = p.bounds
        todo.extend(q for q in split(p, LineString([(hx, miny - 1), (hx, maxy + 1)])).geoms if q.area > 1e-9)
    return out


def footprint(g, length_mm, name):
    minx, miny, maxx, maxy = g.bounds
    s = length_mm / maxx
    cx, cy = maxx * s / 2, maxy * s / 2
    out = [f'(footprint "{name}"', '\t(version 20260206)', '\t(generator "logo_a.py")', '\t(layer "F.Cu")',
           f'\t(descr "SYNTSAMIX logo, concept A sliced, {length_mm:g} mm long, legend print (generated by '
           f'hardware/channel-card/scripts/logo_a.py)")', '\t(tags "logo syntsamix")', '\t(attr board_only exclude_from_pos_files exclude_from_bom)']
    for prop, val, y in (("Reference", "G***", -cy - 1.5), ("Value", name, cy + 1.5)):
        out.append(f'\t(property "{prop}" "{val}" (at 0 {y:.2f} 0) (layer "F.Fab") (hide yes) (uuid "{uuid.uuid4()}")'
                   f' (effects (font (size 1 1) (thickness 0.15))))')
    for p in holeless(g):
        pts = " ".join(f"(xy {x * s - cx:.4f} {y * s - cy:.4f})" for x, y in list(p.exterior.coords)[:-1])
        out.append(f'\t(fp_poly (pts {pts}) (stroke (width 0) (type solid)) (fill yes) (layer "F.SilkS") (uuid "{uuid.uuid4()}"))')
    out.append(")")
    return "\n".join(out) + "\n"


def finest(g, scale):
    """Thinnest slot and bar at a scale (mm per unit)."""
    return min(SLOTS) * scale, min(PITCH - t for t in SLOTS) * scale


def page():
    import logo_concepts as old
    A = build()
    T = build(trails=True)
    SX = build("SX")
    raw = build(kern=False)
    rows = []
    for what, g, L in (("Logo with trails", T, 120), ("Logo with trails", T, 70), ("Without trails", A, 60),
                       ("SX monogram", SX, 20), ("SX monogram", SX, 15)):
        s = L / g.bounds[2]
        slot, bar = finest(g, s)
        h = g.bounds[3] * s
        ok = "yes" if min(slot, bar) >= 0.15 else "no"
        rows.append(f"<tr><td>{what}</td><td class='n'>{L}</td><td class='n'>{h:.1f}</td><td class='n'>{slot:.2f}</td>"
                    f"<td class='n'>{bar:.2f}</td><td>{ok}</td></tr>")
    before = old.svg("A", "#f4f4f4", "#131313", "old", "Concept A as first drawn")
    # power bay strip: the logo with trails 120 mm along it, reading from the front (as in logo_concepts.py)
    PW, PL = 34.8, 360.0
    s = 120.0 / T.bounds[2]
    h = T.bounds[3] * s
    strip = [f'<rect width="{PL}" height="{PW}" fill="#131313"/>',
             f'<rect width="20" height="{PW}" fill="#fff" opacity="0.07"/><rect x="{PL - 20}" width="20" height="{PW}" fill="#fff" opacity="0.07"/>']
    for f in (10, 164, 329, 350):
        strip.append(f'<circle cx="{f}" cy="{PW / 2}" r="2.6" fill="#8d8d8d"/>')
    strip.append(f'<circle cx="310" cy="{PW / 2}" r="3.05" fill="#b9b9b9"/><circle cx="310" cy="{PW / 2}" r="1.5" fill="#46b46a"/>')
    strip.append(f'<path transform="translate(30 {PW / 2 - h / 2:.2f}) scale({s:.4f})" d="{svg_path(T)}" fill="#f4f4f4" fill-rule="evenodd"/>')
    strip_svg = f'<svg viewBox="0 0 {PL} {PW}" role="img" aria-label="Power bay strip seen from the side, logo 120 mm long">{"".join(strip)}</svg>'
    return (PAGE.replace("__HERO__", svg(T, label="SYNTSAMIX logo with speed trails"))
            .replace("__BEFORE__", before).replace("__RAW__", svg(raw, label="Without kerning"))
            .replace("__AFTER__", svg(A, label="With kerning and the new cut rhythm"))
            .replace("__TRAILS__", svg(A, label="Without trails")).replace("__SX__", svg(SX, pad=2, label="SX monogram"))
            .replace("__LIGHT__", svg(T, "#111", "#fff", label="Black on white"))
            .replace("__STRIP__", strip_svg).replace("__ROWS__", "".join(rows)))


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Syntsamix Logo, Sliced</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@600;700&family=Inter:wght@400;600&display=swap">
<style>
/* VOICE: a type designer's proof sheet, exact and quiet
   IDEA: the black FR4 panel with white legend print
   PICTURE: the finished wordmark large on black, then its variants and the strip at true proportion
   COLOUR and TYPE: panel black, print white, one LED green; Barlow Semi Condensed headings, Inter text
   LAYOUT: hero mark full width, then before/after, variants in two columns, proofs table, files */
:root { color-scheme: light dark; --bg: light-dark(#ecebe7, #0e0f0f); --ink: light-dark(#151716, #eceeed);
  --muted: light-dark(#5a605d, #9aa29e); --line: light-dark(#d3d4cf, #2a2e2c); --card: light-dark(#fff, #161817); }
:root[data-theme=light] { color-scheme: light } :root[data-theme=dark] { color-scheme: dark }
* { box-sizing: border-box; min-width: 0 }
body { margin: 0; background: var(--bg); color: var(--ink); font: 16px/1.55 Inter, "Helvetica Neue", Arial, sans-serif; overflow-x: clip }
main { max-width: 1180px; margin: 0 auto; padding: clamp(24px, 4vw, 56px) max(4vw, 16px); display: flex; flex-direction: column; gap: 40px }
h1, h2, h3 { font-family: "Barlow Semi Condensed", "Arial Narrow", sans-serif; margin: 0; line-height: 1.08 }
h1 { font-size: clamp(32px, 5vw, 48px) } h2 { font-size: 26px; margin-bottom: 10px } h3 { font-size: 20px; margin: 12px 0 4px }
p { margin: 0; max-width: 66ch } .lede { color: var(--muted); margin-top: 10px }
svg { display: block; width: 100%; height: auto }
.hero { background: #131313; border-radius: 8px; padding: clamp(20px, 6vw, 72px) }
.pair, .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 14px }
.card .art { background: #131313; border-radius: 4px; padding: 5% }
.card .art.light { background: #fff; border: 1px solid var(--line) }
.card .art.sm { padding: 5% 30% }
.card p { color: var(--muted); font-size: 15px }
.wide { background: #1c1e1d; border-radius: 8px; padding: 16px }
table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; font-size: 15px }
th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--line) } th { color: var(--muted); font-weight: 600 }
td.n, th.n { text-align: right; white-space: nowrap }
.scroll { overflow-x: auto }
ul { margin: 0; padding-left: 1.2em; display: flex; flex-direction: column; gap: 6px; max-width: 70ch }
code { font-size: 14px; overflow-wrap: anywhere }
@media (max-width: 700px) { .pair, .grid { grid-template-columns: minmax(0, 1fr) } }
</style></head><body>
<main>
<header>
<h1>SYNTSAMIX, sliced</h1>
<p class="lede">Concept A developed into the finished logo, with speed trails (your choice): kerned, every stem reaching the baseline, the four cuts on an even rhythm and running on to the left as trails, drawn as filled outlines ready for the panel's legend print.</p>
</header>
<div class="hero">__HERO__</div>
<section>
<h2>What changed</h2>
<div class="pair">
<article class="card"><div class="art">__BEFORE__</div><h3>Before</h3><p>The concept: stems stopped short of the lowest stripe, the cuts were uneven, and the spaces around T and Y looked wider than the rest.</p></article>
<article class="card"><div class="art">__AFTER__</div><h3>After</h3><p>Every stem reaches the baseline, so the bottom stripe runs under the whole word. The cuts sit on an even pitch, slots thickening and bars thinning toward the bottom. The space around T, Y, I and X is tightened by eye, and the A's crossbar now sits level with the middle bars of S and Y, where the first cut begins, so no hairline is left under them.</p></article>
</div>
<ul style="margin-top:14px">
<li><strong>Four cuts,</strong> one per pole of the ladder filter, kept from the concept.</li>
<li><strong>Slant 12°,</strong> stroke and letter shapes unchanged: the same grid letters as the other concepts.</li>
</ul>
</section>
<section>
<h2>Variants</h2>
<div class="grid">
<article class="card"><div class="art">__TRAILS__</div><h3>Without trails</h3><p>The word alone, about 11 % shorter. For a place with no room on the left; the logo with trails is the main one.</p></article>
<article class="card"><div class="art sm">__SX__</div><h3>SX monogram</h3><p>The first and last letters with the same cuts, for small places: the rear panel, a knob cap or an icon.</p></article>
<article class="card"><div class="art light">__LIGHT__</div><h3>Black on white</h3><p>The same outline in one colour on a light ground, for documents and the repository.</p></article>
</div>
</section>
<section>
<h2>On the power bay strip</h2>
<p>Seen from the side of the unit with the front at the left: the logo with its trails 120 mm long, starting 30 mm from the front end, clear of the screws and the power light.</p>
<div class="wide" style="margin-top:12px">__STRIP__</div>
</section>
<section>
<h2>Print proofs</h2>
<div class="scroll"><table><thead><tr><th>Mark</th><th class="n">Length, mm</th><th class="n">Height, mm</th><th class="n">Thinnest slot, mm</th><th class="n">Thinnest bar, mm</th><th>Above 0.15 mm</th></tr></thead>
<tbody>__ROWS__</tbody></table></div>
<ul style="margin-top:12px">
<li><strong>Smallest sizes:</strong> the logo with trails no shorter than 70 mm (60 mm without trails), the monogram no smaller than 15 mm wide. Below that the thinnest slot falls under the PCB maker's legend limit of about 0.15 mm (to check on JLCPCB's capabilities page before ordering).</li>
<li><strong>One colour,</strong> white legend on the black panel, so the logo adds nothing to the panel's cost.</li>
</ul>
</section>
<section>
<h2>Files</h2>
<ul>
<li><code>logo-a.svg</code>, <code>logo-a-trails.svg</code>, <code>logo-sx.svg</code>: filled outlines in one colour at print size.</li>
<li><code>Logo_Syntsamix_120mm.kicad_mod</code> and <code>Logo_Syntsamix_70mm.kicad_mod</code>: KiCad footprints of the logo with trails with the logo as filled polygons on the front legend layer, to place on a panel board. Holes are split so KiCad fills them correctly.</li>
<li>All made by <code>hardware/channel-card/scripts/logo_a.py</code> into its <code>build/</code> folder; the letters are drawn there, not taken from a font.</li>
</ul>
</section>
</main>
</body></html>
"""

if __name__ == "__main__":
    out = os.path.join(HERE, "build")
    os.makedirs(out, exist_ok=True)
    A, T, SX = build(), build(trails=True), build("SX")
    for name, g, L in (("logo-a.svg", A, 105), ("logo-a-trails.svg", T, 120), ("logo-sx.svg", SX, 15)):
        open(os.path.join(out, name), "w").write(svg_file(g, L))
    for L in (120, 70):      # the main logo is the one with trails (the user, 2026-12-04); 70 mm is its smallest size
        name = f"Logo_Syntsamix_{L}mm"
        open(os.path.join(out, name + ".kicad_mod"), "w").write(footprint(T, L, name))
    open(os.path.join(out, "logo-a.html"), "w").write(page())
    print(os.path.join(out, "logo-a.html"))
