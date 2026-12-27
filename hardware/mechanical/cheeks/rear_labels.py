# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""The rear strips' legend print as images (web/label-rear-*.png) for the renders and the 3D page.

    /Applications/FreeCAD.app/Contents/Resources/bin/python rear_labels.py      (any Python 3 with Pillow)

Run after cheeks.py: the connectors and their legends come from its rear_layout(), through web/scene.json.
PROPOSED wording and places (decisions 241-243), not a panel drawing. Each image is one strip seen from the rear
(the strip's larger x on the left), from the top panels' underside down to the bottom rear rail's underside,
white print on a transparent ground. Chrome draws the SVG; its font comes from Google, as in labels.py.
"""
import json
import os
import subprocess

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PX = 16                     # pixels per mm
TEXT = 2.3                  # cap legend size, mm
ABOVE = {"jack": 8.4, "switch": 6.0, "xlr": 16.9, "power": 14.2, "rocker": 12.1}   # legend baseline above the centre


def first_record(path):
    """scene.json holds one record per line; the first is the unit."""
    with open(path) as f:
        f.readline()
        return json.loads(f.readline().rstrip().rstrip(","))


def strip_svg(w, rear, items):
    h = rear["v1"] - rear["v0"]
    o = []
    for text, dx, v, typ in items:
        if not text:
            continue
        x, y = w - dx, rear["v1"] - v - ABOVE[typ]          # seen from the rear: x runs the other way, y down
        size = TEXT if len(text) < 11 else TEXT - 0.2
        o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="middle">{text}</text>')
    return w, h, "".join(o)


def main():
    unit = first_record(os.path.join(HERE, "web", "scene.json"))
    rear = unit["rear"]
    widths = {kind: w for _, w, kind in unit["panels"]}
    b = os.path.join(HERE, "build")
    os.makedirs(b, exist_ok=True)
    for kind, items in rear["layout"].items():
        w, h, body = strip_svg(widths[kind], rear, items)
        W, H = round(w * PX), round(h * PX)
        page = f"""<!DOCTYPE html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@600&display=block">
<style>html, body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; }} svg {{ display: block; }}
text {{ font-family: "Barlow Semi Condensed", "Arial Narrow", sans-serif; font-weight: 600; fill: #f4f4f4; letter-spacing: 0.08px; }}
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
