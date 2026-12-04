# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""SYNTSAMIX logo concepts (the user, 2026-12-04): monochrome, in the spirit of 1980s synthesizer panels, printable
as white legend on black FR4 (or black on white). Custom geometric letters on a grid, drawn as one stroke each, so the
mark is our own and needs no font licence. Writes build/logo.html.

Letter grid: cap height 10 units, letters 8 wide (M 10, I 2), 2 units between letters, stroke centreline 1 unit in
from the box. Concepts: A sliced (italic, four cuts through the lower half: one per ladder pole), B twin-line (italic,
an inline cut through every stroke), C grid (upright, single stroke), D badge (C with a ladder emblem).
Usage: python3 logo_concepts.py
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

LETTERS = {   # (width, path in the letter box, y down, 0..10)
    "S": (8, "M7 1H3A2 2 0 0 0 1 3A2 2 0 0 0 3 5H5A2 2 0 0 1 7 7A2 2 0 0 1 5 9H1"),
    "Y": (8, "M1 1V3A2 2 0 0 0 3 5H5A2 2 0 0 0 7 3V1M4 5V9"),
    "N": (8, "M1 9V3A2 2 0 0 1 3 1H5A2 2 0 0 1 7 3V9"),
    "T": (8, "M1 1H7M4 1V9"),
    "A": (8, "M1 9V3A2 2 0 0 1 3 1H5A2 2 0 0 1 7 3V9M1 5.6H7"),
    "M": (10, "M1 9V3A2 2 0 0 1 3 1H7A2 2 0 0 1 9 3V9M5 1V9"),
    "I": (2, "M1 1V9"),
    "X": (8, "M0.1 -0.2L7.9 10.2M7.9 -0.2L0.1 10.2"),    # runs past the box, clipped flat with the others
}
GAP = 2.0


def word(text="SYNTSAMIX"):
    """The word as one path string and its width in grid units."""
    x, parts = 0.0, []
    for ch in text:
        w, d = LETTERS[ch]
        parts.append(f'<path transform="translate({x} 0)" d="{d}"/>')
        x += w + GAP
    return "".join(parts), x - GAP


WORD, W = word()
SKEW = -12          # degrees, italic concepts


def clipped(uid, sw):
    """The word clipped to the stroke's top and bottom edges, so the X ends flat like the other letters."""
    return (f'<clipPath id="c{uid}"><rect x="-5" y="{1 - sw / 2}" width="{W + 10}" height="{8 + sw}"/></clipPath>'
            f'<g clip-path="url(#c{uid})">{WORD}</g>')


def concept(kind, ink, bg, uid):
    """One logo as an SVG group in grid units (about W + 4 wide, 12 tall)."""
    sk = f'transform="translate(1.6 1) skewX({SKEW})" ' if kind in ("A", "B") else 'transform="translate(1 1)" '
    if kind == "A":     # sliced: thick strokes, four cuts in the lower half, thicker toward the bottom
        cuts = [(5.9, 0.28), (6.9, 0.42), (7.9, 0.56), (8.9, 0.7)]
        rects = "".join(f'<rect x="-5" y="{y}" width="{W + 10}" height="{h}" fill="#000"/>' for y, h in cuts)
        return (f'<defs><mask id="m{uid}" maskUnits="userSpaceOnUse" x="-5" y="-2" width="{W + 14}" height="16">'
                f'<rect x="-5" y="-2" width="{W + 14}" height="16" fill="#fff"/>{rects}</mask></defs>'
                f'<g {sk}><g mask="url(#m{uid})" fill="none" stroke="{ink}" stroke-width="2.4" stroke-linecap="butt" '
                f'stroke-linejoin="round">{clipped(uid, 2.4)}</g></g>')
    if kind == "B":     # twin-line: a wide stroke with a narrow cut of the background down its middle
        return (f'<g {sk}><g fill="none" stroke-linecap="butt" stroke-linejoin="round">'
                f'<g stroke="{ink}" stroke-width="2.4">{clipped(uid + "o", 2.4)}</g>'
                f'<g stroke="{bg}" stroke-width="0.75">{clipped(uid + "i", 2.4)}</g></g></g>')
    if kind == "C":
        return (f'<g {sk}><g fill="none" stroke="{ink}" stroke-width="1.5" stroke-linecap="square" '
                f'stroke-linejoin="round">{clipped(uid, 1.5)}</g></g>')
    # D badge: a ladder emblem (four rungs between two rails) left of the grid wordmark, both in one frame
    rungs = "".join(f'<path d="M{1.6 + k * 1.9} 2.2V9.8"/>' for k in range(4))
    return (f'<g fill="none" stroke="{ink}" stroke-linejoin="round">'
            f'<rect x="0.3" y="0.3" width="{W + 17.4}" height="11.4" rx="1.6" stroke-width="0.6"/>'
            f'<g transform="translate(2.2 0)" stroke-width="0.9"><path d="M0 2.2H8.6M0 9.8H8.6"/>{rungs}</g>'
            f'<path d="M13.6 0.3V11.7" stroke-width="0.6"/>'
            f'<g transform="translate(15.6 1)" stroke-width="1.5" stroke-linecap="square">{clipped(uid, 1.5)}</g></g>')


def box(kind):
    return (W + 18, 12) if kind == "D" else (W + 4, 12)


def svg(kind, ink, bg, uid, label):
    w, h = box(kind)
    return (f'<svg viewBox="-2 -2 {w + 4} {h + 4}" role="img" aria-label="{label}">'
            f'<rect x="-2" y="-2" width="{w + 4}" height="{h + 4}" fill="{bg}"/>{concept(kind, ink, bg, uid)}</svg>')


def power_strip(kind, uid):
    """The power bay's top strip (34.8 x 360 mm, front at the bottom) with the logo reading bottom to top in the
    front run between the rail and the first bracket screw (panel 20 to about 158 mm), clear of the centreline
    screws (10, 164, 329, 350 mm from the front) and the power LED (310 mm)."""
    PW, PL = 34.8, 360.0
    y = lambda f: PL - f                       # distance from the panel's front end -> drawing y
    w, h = box(kind)
    length = 120.0                             # logo length along the strip, mm
    s = length / (w + 2)
    cx = PW / 2
    o = [f'<rect width="{PW}" height="{PL}" fill="#131313" stroke="#000" stroke-width="0.3"/>',
         f'<rect width="{PW}" height="20" fill="#fff" opacity="0.07"/><rect y="{PL - 20}" width="{PW}" height="20" fill="#fff" opacity="0.07"/>']
    for f in (10, 164, 329, 350):
        o.append(f'<circle cx="{cx}" cy="{y(f)}" r="2.6" fill="#8d8d8d"/>')
    o.append(f'<circle cx="{cx}" cy="{y(310)}" r="3.05" fill="#b9b9b9"/><circle cx="{cx}" cy="{y(310)}" r="1.5" fill="#46b46a"/>')
    o.append(f'<text x="{cx}" y="{y(310) + 7.2}" fill="#f4f4f4" font-size="2.5" font-weight="600" text-anchor="middle" '
             f'font-family="Barlow Semi Condensed, Arial Narrow, sans-serif">POWER</text>')
    start = 30.0                               # logo starts 30 mm from the front end, reads toward the rear
    o.append(f'<g transform="translate({cx - h * s / 2} {y(start)}) rotate(-90) scale({s})">{concept(kind, "#f4f4f4", "#131313", uid)}</g>')
    return f'<svg viewBox="-1 -1 {PW + 2} {PL + 2}" role="img" aria-label="Power bay strip with concept {kind}">{"".join(o)}</svg>', s


CONCEPTS = [
    ("A", "Sliced", "Italic letters cut by four bars that thicken toward the bottom, the 1980s speed-stripe look. Four cuts, one per pole of the ladder filter."),
    ("B", "Twin-line", "Italic letters drawn as two parallel lines, like the inline lettering on 1980s panels and cassette covers. Lightest on the panel."),
    ("C", "Grid", "The bare letterforms: upright, one even stroke, rounded corners on a grid. Quiet and technical; the base the others are built on."),
    ("D", "Badge", "The grid letters in a frame with a ladder emblem: two rails and four rungs. Works as a nameplate."),
]


def page():
    cards, strips, rows = [], [], []
    for i, (k, name, text) in enumerate(CONCEPTS):
        cards.append(f'<article class="card"><div class="dark">{svg(k, "#f4f4f4", "#131313", f"d{i}", f"Concept {k} on black")}</div>'
                     f'<div class="light">{svg(k, "#111", "#fff", f"l{i}", f"Concept {k} on white")}</div>'
                     f'<h3>{k} · {name}</h3><p>{text}</p></article>')
        s_svg, s = power_strip(k, f"p{i}")
        strips.append(f'<figure>{s_svg}<figcaption>{k}</figcaption></figure>')
        w, h = box(k)
        fine = {"A": 0.28, "B": 0.75, "C": 1.5, "D": 0.6}[k]
        rows.append(f'<tr><td>{k} · {name}</td><td class="n">{h * s:.1f}</td><td class="n">{fine * s:.2f}</td>'
                    f'<td class="n">{fine * 60 / (w + 2):.2f}</td></tr>')
    return PAGE.replace("__CARDS__", "".join(cards)).replace("__STRIPS__", "".join(strips)).replace("__ROWS__", "".join(rows))


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Syntsamix Logo Concepts</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@500;600;700&family=Inter:wght@400;600&display=swap">
<style>
/* VOICE: a design sheet from a synth maker's drawing office, plain and exact
   IDEA: the black FR4 panel the logo is printed on
   PICTURE: the four marks large on black, then on the power strip at print size
   COLOUR and TYPE: black panel, white print, one LED green; Barlow Semi Condensed for headings, Inter for text
   LAYOUT: marks first in a two-column grid, then the strips in a row, then the print check */
:root { color-scheme: light dark; --bg: light-dark(#ecebe7, #0e0f0f); --ink: light-dark(#151716, #eceeed);
  --muted: light-dark(#5a605d, #9aa29e); --line: light-dark(#d3d4cf, #2a2e2c); --card: light-dark(#ffffff, #161817); }
:root[data-theme=light] { color-scheme: light } :root[data-theme=dark] { color-scheme: dark }
* { box-sizing: border-box; min-width: 0 }
body { margin: 0; background: var(--bg); color: var(--ink); font: 16px/1.55 Inter, "Helvetica Neue", Arial, sans-serif; overflow-x: clip }
main { max-width: 1180px; margin: 0 auto; padding: clamp(24px, 4vw, 56px) max(4vw, 16px); display: flex; flex-direction: column; gap: 36px }
h1, h2, h3 { font-family: "Barlow Semi Condensed", "Arial Narrow", sans-serif; margin: 0; line-height: 1.08 }
h1 { font-size: clamp(32px, 5vw, 48px); text-wrap: balance } h2 { font-size: 26px; margin-bottom: 10px } h3 { font-size: 21px; margin: 14px 0 4px }
p { margin: 0; max-width: 66ch } .lede { color: var(--muted); margin-top: 10px }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 14px }
.card svg { display: block; width: 100%; height: auto }
.dark { background: #131313; border-radius: 4px; padding: 6% 5% }
.light { background: #fff; border: 1px solid var(--line); border-radius: 4px; padding: 3% 30% 3% 5%; margin-top: 10px }
.card p { color: var(--muted); font-size: 15px }
.strips { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; background: #1c1e1d; border-radius: 8px; padding: 18px }
.strips figure { margin: 0; text-align: center } .strips svg { width: 100%; max-width: 120px; height: auto; display: block; margin: 0 auto }
.strips figcaption { color: #c9cfcc; font: 600 15px "Barlow Semi Condensed", sans-serif; margin-top: 6px }
table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; font-size: 15px }
th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--line) } th { color: var(--muted); font-weight: 600 }
td.n, th.n { text-align: right; white-space: nowrap }
ul { margin: 0; padding-left: 1.2em; display: flex; flex-direction: column; gap: 6px; max-width: 70ch }
@media (max-width: 700px) { .grid { grid-template-columns: minmax(0, 1fr) } .strips { grid-template-columns: repeat(2, minmax(0, 1fr)) } }
</style></head><body>
<main>
<header>
<h1>SYNTSAMIX logo concepts</h1>
<p class="lede">Four monochrome marks in the spirit of 1980s synth panels, each built from the same custom letters on a grid: original lettering, no font licence, and a single print colour, so they cost nothing on the panel.</p>
</header>
<section class="grid">__CARDS__</section>
<section>
<h2>On the power bay strip</h2>
<p>The plain strip at the right end of the unit carries only the power light, so the logo can run up it, reading from the front, between the front rail and the first bracket screw. Drawn at the strip's true proportions: 34.8 × 360 mm, logo 120 mm long.</p>
<div class="strips" style="margin-top:14px">__STRIPS__</div>
</section>
<section>
<h2>Print check</h2>
<table><thead><tr><th>Concept</th><th class="n">Letter height on the strip, mm</th><th class="n">Finest detail there, mm</th><th class="n">Finest detail at 60 mm long, mm</th></tr></thead>
<tbody>__ROWS__</tbody></table>
<ul style="margin-top:12px">
<li><strong>The maker's limits</strong> are about 0.15 mm for a line and a gap in the legend print; every concept stays above them on the strip and at 60 mm long (a small mark on the master panel), to check on JLCPCB's capabilities page before ordering.</li>
<li><strong>For KiCad,</strong> the chosen mark is exported as outlines and imported on the legend layer of the panel.</li>
<li><strong>Original lettering:</strong> the letters are drawn here, not taken from a font or another maker's logo.</li>
</ul>
</section>
</main>
</body></html>
"""

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
    out = os.path.join(HERE, "build", "logo.html")
    open(out, "w").write(page())
    print(out)
