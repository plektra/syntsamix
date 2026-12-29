# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""The rear strips' legend print as images (web/label-rear-*.png) for the renders and the 3D page.

    /Applications/FreeCAD.app/Contents/Resources/bin/python rear_labels.py      (any Python 3 with Pillow)

Run after cheeks.py: the connectors and their legends come from its rear_layout(), through web/scene.json.
PROPOSED wording, places and graphics (decisions 241-243), not a panel drawing. Each image is one strip seen from
the rear (the strip's larger x on the left), from the top panels' underside down to the bottom rear rail's
underside, white print on a transparent ground. Chrome draws the SVG; its font comes from Google, as in labels.py.

Every group of connectors (GROUPS) stands in a frame with its legends in a band along the top: the band is
filled, with the legends left open in it, on outputs and only ruled off on inputs, as the key on the master
shows. Frames one above the other share their line. A group with a title has it in the middle of the band, and
each connector keeps only the last word of its legend (DIRECT OUT, with L and R above the jacks): every pair
has one, and the pairs with mono normalling say L/MONO (decisions 21, 24).

Small print, facts from the decisions: the XLR pins under MAIN OUT (244), the brick plug's pins under the power
frame (100), balanced or not under the key (SPEC; SC IN is tip only, 163). The ends of the ground-lift toggle
(LIFT up, GND down) are PROPOSED: nothing rules how the switch is turned.
"""
import json
import os
import subprocess

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PX = 16                     # pixels per mm
TEXT = 2.3                  # cap legend size, mm
LINE = 0.3                  # frame line
RADIUS = 1.0                # frame corners
BAND = 0.65                 # band above and below its legend
SMALL = 1.7                 # small print
PITCH = 2.7                 # its line pitch
# per connector type: legend baseline above the centre, frame edge below the centre, frame edge beside the centre
ABOVE = {"jack": 8.4, "switch": 8.4, "xlr": 18.25, "power": 14.2, "rocker": 14.2}
BELOW = {"jack": 7.9, "switch": 7.9, "xlr": 17.75, "power": 13.6, "rocker": 13.6}
BESIDE = {"jack": 8.0, "switch": 8.0, "xlr": 14.0, "power": 8.0, "rocker": 8.4}
# the frames of each strip: (legends in the frame, "out" or "in", legend of a frame whose width it takes, title,
# True where L alone works as mono)
GROUPS = {
    "channel": [(("IN L/MONO", "IN R"), "in", None, "INPUT", True), (("DIRECT L", "DIRECT R"), "out", None, "DIRECT OUT")],
    "master": [(("MAIN L", "MAIN R"), "out", None, "MAIN OUT"), (("BOOTH L", "BOOTH R"), "out", "MAIN L", "BOOTH OUT"),
               (("SC IN",), "in", None), (("GND LIFT",), "in", None),
               (("SEND 1 L", "SEND 1 R"), "out", None, "SEND 1", True), (("SEND 2 L", "SEND 2 R"), "out", None, "SEND 2", True),
               (("RETURN 1 L", "RETURN 1 R"), "in", None, "RETURN 1", True),
               (("RETURN 2 L", "RETURN 2 R"), "in", None, "RETURN 2", True)],
    "bay": [(("24 V DC", "POWER"), "in", None)],
}
DC = "24 V DC"              # drawn as 24 V and the direct current symbol
TOGGLE = ("LIFT", "GND")    # above and below the ground-lift switch
XLR_PINS = "1 GND · 2 HOT · 3 COLD"
DC_PINS = ("PINS 1, 4: +24 V", "PINS 2, 3: 0 V")
BALANCE = ("IN AND OUT JACKS: BALANCED TRS, TS OK", "SC IN: UNBALANCED TS")


def first_record(path):
    """scene.json holds one record per line; the first is the unit."""
    with open(path) as f:
        f.readline()
        return json.loads(f.readline().rstrip().rstrip(","))


def frames(kind, items):
    """Each group's frame in strip coordinates: x0, x1, v of the bottom, the band's lower edge and the top."""
    at = {text: (dx, v, typ) for text, dx, v, typ in items if text}
    out, by_name = [], {}
    for names, way, wide, *more in GROUPS[kind]:
        m = [at[n] for n in names]                       # a legend missing from the layout stops the script here
        f = {"x0": min(dx - BESIDE[t] for dx, v, t in m), "x1": max(dx + BESIDE[t] for dx, v, t in m),
             "bot": min(v - BELOW[t] for dx, v, t in m), "base": max(v + ABOVE[t] for dx, v, t in m),
             "way": way, "names": names, "wide": wide, "title": more[0] if more else None,
             "mono": len(more) > 1 and more[1], "types": {t for dx, v, t in m}}
        f["band"], f["top"] = f["base"] - BAND, f["base"] + TEXT + BAND
        out.append(f)
        for n in names:
            by_name[n] = f
    for f in out:
        if f["wide"]:
            f["x0"], f["x1"] = by_name[f["wide"]]["x0"], by_name[f["wide"]]["x1"]
    for a in out:                                        # one frame just above another: one line for both
        for b in out:
            if 0 < a["bot"] - b["top"] < 1.0 and a["x0"] < b["x1"] and b["x0"] < a["x1"]:
                a["bot"] = b["top"] = (a["bot"] + b["top"]) / 2
    return out, by_name


def band_path(x0, x1, yt, yb, r=RADIUS):
    return (f'<path d="M{x0:.2f},{yb:.2f} V{yt + r:.2f} A{r},{r} 0 0 1 {x0 + r:.2f},{yt:.2f} H{x1 - r:.2f} '
            f'A{r},{r} 0 0 1 {x1:.2f},{yt + r:.2f} V{yb:.2f} Z"/>')


def legend(text, x, y, size=None):
    """One legend centred on x; the DC legend gets the direct current symbol (a line over a broken line)."""
    size = size or (TEXT if len(text) < 11 else TEXT - 0.2)
    if text != DC:
        return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="middle">{text}</text>'
    s, t = x + 1.9, y - 1.45                             # symbol's left end and its upper line
    return (f'<text x="{s - 0.7:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="end">24 V</text>'
            f'<path d="M{s:.2f},{t:.2f} h2.7 M{s:.2f},{t + 0.85:.2f} h0.7 m0.3,0 h0.7 m0.3,0 h0.7" '
            f'class="sym"/>')


def strip_svg(kind, w, rear, items):
    h = rear["v1"] - rear["v0"]
    X, Y = (lambda dx: w - dx), (lambda v: rear["v1"] - v)   # seen from the rear: x runs the other way, y down
    fr, by_name = frames(kind, items)
    lines, fills, cut, white = [], [], [], []
    for f in fr:
        x0, x1, yt, yb, ym = X(f["x1"]), X(f["x0"]), Y(f["top"]), Y(f["bot"]), Y(f["band"])
        lines.append(f'<rect x="{x0:.2f}" y="{yt:.2f}" width="{x1 - x0:.2f}" height="{yb - yt:.2f}" rx="{RADIUS}"/>')
        if f["way"] == "out":
            fills.append(band_path(x0, x1, yt, ym))
        else:
            lines.append(f'<path d="M{x0:.2f},{ym:.2f} H{x1:.2f}"/>')
    for text, dx, v, typ in items:
        if not text:
            continue
        f = by_name.get(text)
        x, y = X(dx), Y(f["base"] if f else v + ABOVE[typ])
        if f and f["title"]:
            text = text.split()[-1]
            if f["mono"] and text == "L":
                text = "L/MONO"                          # wider: a little outward, clear of the title
                x += 2.5 if dx < (f["x0"] + f["x1"]) / 2 else -2.5
        if typ == "switch":
            white.append(legend(TOGGLE[0], X(dx), Y(v + 5.3), SMALL - 0.2))
            white.append(legend(TOGGLE[1], X(dx), Y(v - 6.9), SMALL - 0.2))
        (cut if f and f["way"] == "out" else white).append(legend(text, x, y))
    for f in fr:
        if f["title"]:
            (cut if f["way"] == "out" else white).append(legend(f["title"], X((f["x0"] + f["x1"]) / 2), Y(f["base"])))
    for f in fr:                                         # small print under a frame
        under = [XLR_PINS] if "xlr" in f["types"] else DC_PINS if "power" in f["types"] else ()
        for k, line in enumerate(under):
            white.append(legend(line, X((f["x0"] + f["x1"]) / 2), Y(f["bot"] - 2.6 - PITCH * k), SMALL))
    if kind == "master":                                 # the key, on the bottom rear rail between its screws
        kw, kh, y = 9.0, 3.4, Y(rear["v0"] + 10.0) - 1.7
        xo, xi = w / 2 - kw - 1.0, w / 2 + 1.0
        fills.append(f'<rect x="{xo:.2f}" y="{y:.2f}" width="{kw}" height="{kh}" rx="0.6"/>')
        lines.append(f'<rect x="{xi:.2f}" y="{y:.2f}" width="{kw}" height="{kh}" rx="0.6"/>')
        cut.append(legend("OUTPUT", xo + kw / 2, y + 2.4, 1.9))
        white.append(legend("INPUT", xi + kw / 2, y + 2.4, 1.9))
        for k, line in enumerate(BALANCE):
            white.append(legend(line, w / 2, y + kh + 2.6 + PITCH * k, SMALL))
    body = (f'<mask id="open"><rect width="{w}" height="{h:.2f}" fill="#fff"/><g class="cut">{"".join(cut)}</g></mask>'
            f'<g class="line">{"".join(lines)}</g><g class="fill" mask="url(#open)">{"".join(fills)}</g>{"".join(white)}')
    return w, h, body


def main():
    unit = first_record(os.path.join(HERE, "web", "scene.json"))
    rear = unit["rear"]
    widths = {kind: w for _, w, kind in unit["panels"]}
    b = os.path.join(HERE, "build")
    os.makedirs(b, exist_ok=True)
    for kind, items in rear["layout"].items():
        w, h, body = strip_svg(kind, widths[kind], rear, items)
        W, H = round(w * PX), round(h * PX)
        page = f"""<!DOCTYPE html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@600&display=block">
<style>html, body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; }} svg {{ display: block; }}
text {{ font-family: "Barlow Semi Condensed", "Arial Narrow", sans-serif; font-weight: 600; fill: #f4f4f4; letter-spacing: 0.08px; }}
.line, .sym {{ fill: none; stroke: #f4f4f4; stroke-width: {LINE}; }} .fill {{ fill: #f4f4f4; }}
.cut text {{ fill: #000; stroke: #000; stroke-width: 0.16; }} .cut .sym {{ stroke: #000; }}
</style><svg width="{W}" height="{H}" viewBox="0 0 {w} {h}">{body}</svg>"""
        html, png = os.path.join(b, f"rear-{kind}.html"), os.path.join(b, f"rear-{kind}.png")
        open(html, "w").write(page)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},{H}",
                        "--default-background-color=00000000", "--virtual-time-budget=10000",
                        f"--user-data-dir={os.path.join(b, 'chrome')}", f"--screenshot={png}", "file://" + html],
                       check=True, capture_output=True, timeout=120)
        im = Image.open(png).convert("RGBA")
        assert im.size == (W, H), im.size
        im.save(os.path.join(HERE, "web", f"label-rear-{kind}.png"), optimize=True)
        print(kind, im.size)


if __name__ == "__main__":
    main()
