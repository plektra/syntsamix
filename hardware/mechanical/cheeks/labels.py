# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""The top panels' legend print as images (web/label-*.png) for the renders and the 3D page.

    /Applications/FreeCAD.app/Contents/Resources/bin/python labels.py      (any Python 3 with Pillow)

The art comes from hardware/channel-card/scripts/panel_art.py (art B2) and panel_render.py, with the knobs, caps and
jacks left out: those are solids in the model. panel_render.py still has the rows from before decisions 222, 228 and
233, so the channel strip is laid out here from docs/MECHANICAL.md and the "Mixer Top Panels" drawing. The master is
the third draft (104.8 mm of controls) centred on decision 162's 139.8 mm panel. The logo needs
hardware/channel-card/scripts/build/logo-a-trails.svg (logo_a.py). Chrome draws the SVG; its font comes from Google.
"""
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "channel-card", "scripts"))
import panel_render as pr  # noqa: E402
import panel_art as art  # noqa: E402

M = pr.master
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PX = 11                     # pixels per mm: a 360 mm panel stays under the 4096 px texture limit
MASTER_W = 139.8
STAGES = [(314.5, "INPUT"), (288.0, "FILTER"), (188.6, "SENDS"), (134.3, "BUS"), (116.6, "LEVEL")]
METER_CLIP = 78.0           # decision 233
POTS = [("TRIM", 303, 8.5, 12, None, 0), ("CV AMT", 261, 8.5, 12, None, 0), ("CUTOFF", 236, 16.5, 19, 14.7, 1.5),
        ("RESONANCE", 211, 24.5, 12, None, 0), ("AUX 1", 173, 10.0, 12, None, 0), ("AUX 2", 151, 23.0, 12, None, 0),
        ("BALANCE", 107, 24.5, 12, None, 0)]
# button and jack legends: (text, u, d of the baseline)
LEGENDS = [("LOW CUT", 24.5, 295.5), ("CV IN", 8.5, 273.5), ("CV OUT", 24.5, 273.5), ("+KNOB", 24.5, 253.5),
           ("BYPASS", 8.5, 210.05), ("HPF", 8.5, 197.6), ("SC", 5.0, 119.5), ("DUCK", 16.5, 119.5),
           ("COMP", 28.0, 119.5), ("PFL", 8.5, 103.925), ("MUTE", 8.5, 91.5)]
pr.SCALES["BALANCE"] = [(0.0, "L"), (0.5, ""), (1.0, "R")]
art.knob_top = lambda *a, **k: ""       # print only
art.fader_cap = lambda *a, **k: ""


def channel(x0):
    X, Y = (lambda u: x0 + u + pr.OFF_U), art.Y
    o = [art.header(x0, d, name, "B2") for d, name in STAGES]
    for name, d, u, dia, dy, shift in POTS:
        s = art.knob(X(u), Y(d), dia, name, pr.SCALES[name], dy, pr.TICKS.get(name))
        if shift:                       # CUTOFF's legend stands 1.5 mm to the right, clear of the BYPASS cap
            s = s.replace(f'<text x="{X(u)}" y="{Y(d) + dy}"', f'<text x="{X(u) + shift}" y="{Y(d) + dy}"')
        o.append(s)
    for text, u, d in LEGENDS:
        o.append(f'<text x="{X(u)}" y="{Y(d)}" class="lega" text-anchor="middle">{text}</text>')
    yj = Y(281)
    o.append(f'<path d="M{X(13.9)} {yj}H{X(18.5)}" class="artline"/><path d="M{X(18.1)} {yj - 0.6}l1.0 0.6l-1.0 0.6z" fill="#f4f4f4"/>')
    for i, (lab, _) in enumerate(pr.METER):
        o.append(f'<text x="{X(pr.METER_U) + 3.4}" y="{Y(METER_CLIP - 6 * i) + 0.75}" class="sca">{lab}</text>')
    fx = X(pr.FADER_U)
    o.append(f'<path d="M{fx - pr.FADER_RAIL} {Y(27)}V{Y(87)}" class="tick"/>')
    for lab, pc in pr.FADER:
        y = Y(27 + 0.6 * pc)
        o.append(f'<path d="M{fx - pr.FADER_RAIL} {y}h{-2.6 if lab == "0" else -1.5}" class="tick"/>'
                 f'<text x="{fx - pr.FADER_RAIL - 3.2}" y="{y + 0.75}" class="sca" text-anchor="end">{lab}</text>')
    return "".join(o)


def master(x0):
    o = [art.header(x0, d, name, "B2", MASTER_W) for d, name in art.M_STAGES]
    keep, art.M_STAGES = art.M_STAGES, []
    o.append(art.master_strip(x0 + (MASTER_W - M.PW) / 2, "B2"))
    art.M_STAGES = keep
    return "".join(o)


def main():
    css = pr.PAGE[pr.PAGE.index("<style>") + 7: pr.PAGE.index("</style>")] + art.CSS_EXTRA
    w = pr.PW + MASTER_W + pr.PW
    xs = {"channel": (0.0, pr.PW), "master": (pr.PW, MASTER_W), "bay": (pr.PW + MASTER_W, pr.PW)}
    logo = os.path.join(pr.HERE, "build", "logo-a-trails.svg")
    if not os.path.exists(logo):
        sys.exit("run logo_a.py first (needs shapely): " + logo)
    svg = channel(xs["channel"][0]) + master(xs["master"][0]) + pr.power_strip(xs["bay"][0])
    W, H = round(w * PX), round(pr.PL * PX)
    page = f"""<!DOCTYPE html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@500;600;700&display=block">
<style>{css}
:root {{ --tech: "Barlow Semi Condensed", "Arial Narrow", sans-serif; }}
html, body {{ margin: 0; padding: 0; background: #131313; overflow: hidden; }} svg {{ display: block; }}
.panel, .rail, .screw, .slot, .capbtn, .nut, .hole, .tape, .cap, .bezel, .slotf {{ display: none; }}
</style><svg width="{W}" height="{H}" viewBox="0 8 {w} {pr.PL}">{svg}</svg>"""
    b = os.path.join(HERE, "build")
    os.makedirs(b, exist_ok=True)
    html, png = os.path.join(b, "labels.html"), os.path.join(b, "labels.png")
    open(html, "w").write(page)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},{H}",
                    "--virtual-time-budget=10000", f"--user-data-dir={os.path.join(b, 'chrome')}",
                    f"--screenshot={png}", "file://" + html], check=True, capture_output=True, timeout=120)
    im = Image.open(png).convert("RGB")
    assert im.size == (W, H), im.size
    for name, (x, pw) in xs.items():
        im.crop((round(x * PX), 0, round((x + pw) * PX), H)).quantize(64).save(os.path.join(HERE, "web", f"label-{name}.png"), optimize=True)


if __name__ == "__main__":
    main()
