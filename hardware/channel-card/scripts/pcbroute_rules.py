# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card routing: the rules and the fixed copper, as data (no pcbnew here).

The routing is a build, as on the ESP32-PDM pdm-4ch board: the board's copper is the output of these scripts
(pf_export.py -> fr_route.py (Freerouting) -> pcbroute_build.py; pf_route.py + pf_core.c for the critical nets), never drawn on the board alone.

Coordinates everywhere: the design coordinates of floorplan.py, d = mm from the card's front edge, u = mm from its
left edge seen from above; on the KiCad sheet x = X0 + d, y = Y0 + u.

Everything marked [proposed] waits for the user's confirmation.
"""
import json
import os

X0, Y0 = 50.0, 100.0            # as floorplan.py
L, W = 318.0, 33.0              # board, mm

# Board rules (project file): track and clearance. 0.15 mm since the re-placement with the HPF and BALANCE
# (2026-12-20): at 0.2 mm one track passes between the pads of an 0805 part and the 557-part card stood still in
# the router; at 0.15 mm two pass. Confirmed by decision 238.
TRACK, CLEARANCE = 0.15, 0.15
ZONE_CLEARANCE = 0.2            # planes and pours keep 0.2 mm to foreign copper
VIA, VIA_DRILL = 0.6, 0.3
EDGE = 0.5                      # copper to the board edge

# Copper layers (decision 238): KiCad's F.Cu, In1 to In4, B.Cu are L1 to L6. First choice: three signal layers, each
# beside an AGND plane. PCB_STACK=4 selects the fallback, four signal layers with the comb on L5, for a trial.
STACK = int(os.environ.get('PCB_STACK', '3'))
SIGNAL = {3: ('F.Cu', 'In2.Cu', 'B.Cu'), 4: ('F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu')}[STACK]
AGND_LAYERS = {3: ('In1.Cu', 'In4.Cu'), 4: ('In1.Cu',)}[STACK]
COMB_LAYER = {3: 'In3.Cu', 4: 'In4.Cu'}[STACK]

# Plane nets: every pad gets a short stub and a via into its plane (a "tie"); through-hole pads inside their plane
# connect in the plane itself. AGND is solid on AGND_LAYERS; +15V and -15V are the comb on COMB_LAYER.
AGND = "AGND"
RAILS = ("+15V", "-15V")
TIE_WIDTH = 0.3

# Track widths by net name; every other net is TRACK wide. PGND, +5V, +5V_SW and VEE are tracks (decisions 215, 259).
WIDTH = {
    "PGND": 0.4,
    "+5V": 0.3,
    "+5V_SW": 0.3,
    "VEE": 0.3,
    "/Chain and power/+20V_RAW": 0.5,
    "/Chain and power/-20V_RAW": 0.5,
}

# Regulator tab copper on the underside (floorplan.py REG_COPPER; decision 110): (net, d0, d1, u0, u1)
REG_COPPER = [
    ("/Chain and power/-20V_RAW", 61.5, 81.5, 0.5, 16.3),   # U502 (LM337) tab
    ("+15V", 61.5, 80.5, 16.7, 32.5),                        # U501 (LM317) tab
]

THERMAL_GAP, THERMAL_SPOKE = 0.25, 0.4   # thermal relief of through-hole pads in the planes and pours
STITCH, STITCH_INSET = 2.5, 1.0   # stitching via grid over each tab area and its distance from the area's edge
STITCH_TOP_KEEP = 1.5             # a stitching via stays this far from the pads of the top side (and of pins)

# The supply layer (decision 215): a comb. The -15V spine runs along the left edge (u 0.5-2.5) with fingers toward the right,
# the +15V spine along the right edge (u 30.5-32.5) with fingers toward the left; fingers alternate along the card,
# so every pad has its rail's finger within about 4.5 mm. Under the regulators the fingers give way to a -20V_RAW
# island (U502's tab, heat) and a +15V block (U501's tab, which is the +15V rail).
SPINE = 2.0
FINGER, GAP = 4.2, 0.3          # finger width and the gap between fingers of the two rails
RAW_ISLAND = ("/Chain and power/-20V_RAW", 61.5, 81.5, SPINE + EDGE + GAP + 0.2, 16.3)
P15_BLOCK = (61.5, 81.5, 16.7)  # d0, d1, and the u it reaches up to from the +15V spine


def comb():
    """-> {net: outline [(d, u), ...]} of the two rail areas."""
    lo, hi = EDGE, L - EDGE
    u_m, u_p = EDGE, W - EDGE                         # outer edges of the -15V and +15V spines
    tip_m, tip_p = u_p - SPINE - GAP, u_m + SPINE + GAP   # where the fingers of each rail end
    skip0, skip1 = P15_BLOCK[0] - GAP, P15_BLOCK[1] + GAP
    fm, fp = [], []
    d = lo
    while d < hi - 1.0:
        for lst in (fp, fm):
            a, e = d, min(d + FINGER, hi)
            if e - a >= 1.5 and not (a < skip1 and e > skip0):
                lst.append((a, e))
            d += FINGER + GAP
    # -15V: spine at the left edge (small u), fingers toward larger u
    m = [(lo, u_m), (hi, u_m), (hi, u_m + SPINE)]
    for a, e in reversed(fm):
        m += [(e, u_m + SPINE), (e, tip_m), (a, tip_m), (a, u_m + SPINE)]
    m.append((lo, u_m + SPINE))
    # +15V: spine at the right edge (large u), fingers toward smaller u, and the block under U501
    fpb = sorted(fp + [(P15_BLOCK[0], P15_BLOCK[1])])
    p = [(lo, u_p), (hi, u_p), (hi, u_p - SPINE)]
    for a, e in reversed(fpb):
        tip = P15_BLOCK[2] if (a, e) == (P15_BLOCK[0], P15_BLOCK[1]) else tip_p
        p += [(e, u_p - SPINE), (e, tip), (a, tip), (a, u_p - SPINE)]
    p.append((lo, u_p - SPINE))

    def clean(pts):
        out = []
        for q in pts:
            if not out or abs(out[-1][0] - q[0]) > 1e-6 or abs(out[-1][1] - q[1]) > 1e-6:
                out.append((round(q[0], 4), round(q[1], 4)))
        return out
    return {"-15V": clean(m), "+15V": clean(p)}


def guards():
    """-> [(net, d0, d1, u0, u1)]: comb copper only its own net may put a via into. The two spines: each is its rail's
    only link along the card, and the clearance hole of one foreign via beside a pin cut the 2 mm +15V spine in two."""
    return [("-15V", EDGE, L - EDGE, EDGE, EDGE + SPINE), ("+15V", EDGE, L - EDGE, W - EDGE - SPINE, W - EDGE)]


def width(net):
    return WIDTH.get(net, TRACK)


def netclasses(pro):
    """Write the widths above into a KiCad project (dict) as net classes: the Specctra export takes them from there."""
    ns = pro['net_settings']
    default = next(c for c in ns['classes'] if c['name'] == 'Default')
    default.update(track_width=TRACK, clearance=CLEARANCE, via_diameter=VIA, via_drill=VIA_DRILL)
    by = {}
    for n in (AGND,) + RAILS:
        by.setdefault(TIE_WIDTH, []).append(n)
    for n, w in WIDTH.items():
        by.setdefault(w, []).append(n)
    ns['classes'], ns['netclass_patterns'] = [default], []
    for i, w in enumerate(sorted(by, reverse=True)):
        name = 'W%.1f' % w
        ns['classes'].append(dict(default, name=name, priority=i, track_width=w))
        ns['netclass_patterns'] += [{'netclass': name, 'pattern': n} for n in by[w]]
    return pro


def tie_kind(net):
    """0 routed pad to pad, 1 tied to its rail's comb area, 2 tied to the AGND plane."""
    return 2 if net == AGND else 1 if net in RAILS else 0


# The critical nets (the user, 2026-12-06: fix them first, route the rest around them). They are routed before
# everything else, alone on the empty board, so each takes its most direct path with the fewest vias
# (pf_export.py --nofixed, pf_route.py --critical), and the result is kept as pcbroute_fixed.json: locked copper
# that every later run routes around. A path changed by hand is changed in that file.
#   receiver (decision 143): J1's four legs past their TVS to R1-R4, on to the TL072's summing nodes
#   ESD (decisions 210, 211): the CV jack tips at their clamps
#   FREQ legs (decisions 130, 141): the SSI2144 control nodes, and the V/OCT trimmer's net FLAD (decision 230)
#   HPF (decision 217): the current inputs of the integrator-2 and damping cells
# The bus lines between the bus switches and the chain header J501 were in this list until the HPF came
# (2026-12-19): routed first, their 15 tracks boxed in the SC send switch U304 (five pads sealed) and walled off
# the stretch d 140 to 200 that the HPF block shares with them; the full routing then stood still at about 67 000
# conflict cells. They are routed with all the other nets now (BUSES is kept for the layout report).
BUSES = ['/%s_%s' % (b, c) for b in ('MAIN', 'COMP', 'AUX1', 'AUX2', 'CUE', 'FLT1', 'FLT2') for c in 'LR'] + ['/SC']
# Supply pads routed with the critical nets: left for later, the locked FREQ tracks closed the pad's way out
# (U101.16, 2026-12-20)
CRITICAL_TIES = ['U101.16', 'U102.16']
CRITICAL = (
    ['/Input/IN_L+', '/Input/IN_L-', '/Input/IN_R+', '/Input/IN_R-']
    + ['Net-(C%d-Pad1)' % i for i in (1, 2, 3, 4)]
    + ['Net-(U1A--)', 'Net-(U1A-+)', 'Net-(U1B--)', 'Net-(U1B-+)']
    + ['Net-(D187-A1)', 'Net-(D188-A)']
    + ['Net-(U101-FREQ_CTRL)', 'Net-(U102-FREQ_CTRL)', 'Net-(R108-Pad2)', 'Net-(R158-Pad2)', '/Filter/FLAD']
    + ['Net-(U61%d-IIN%d)' % (c, i) for c in (2, 3) for i in (1, 2)])

# Nets kept apart (decision 241): the direct output carries the channel's own signal back to the input header, at up
# to +28 dB over the input with TRIM at maximum, so its copper and parts, and the pre-fader nets that feed it, keep
# APART_MM on a layer from the input nets ahead of the trim gain: the receiver legs and nodes, the receiver outputs
# and the trim stage's summing nodes (an AGND plane lies between the signal layers). On J1 itself pin 1 (DO_L) stands 2.54 mm
# from pin 3 (IN_L+): the header's pinout, INPUT-MODULE.md. placement.py --add places by it, pf_export.py --keep
# gives the router keep-out areas for it (APART_PAD is left open round the direct output's own pads, so a track can
# leave J1's pins), and layout_report.py reports the least distances.
DIRECT_OUT = ['/DO_L', '/DO_R', '/L_PRE', '/R_PRE']
INPUT_NODES = CRITICAL[:12] + ['Net-(C5-Pad1)', 'Net-(C6-Pad1)', 'Net-(D2-K)', 'Net-(D4-K)', '/Input/L_RV', '/Input/R_RV']
APART = [(DIRECT_OUT, INPUT_NODES)]
APART_MM = 1.0
APART_PAD = 0.5

# Nets that never give way to a new net on the routed board (pf_one.py --breach), besides the critical, supply, plane
# and input nets: the SSI2144s' own nodes (ladder capacitors, Q and offset pins, the output current into the I-V amplifier) and the bus lines to J501.
NO_RIP = ('Net-(U101-', 'Net-(U102-', 'Net-(R109-', 'Net-(R159-', '/Filter/L_IV', '/Filter/R_IV') + tuple(BUSES)

# Fixed copper: tracks {net, layer, width, pts} and vias {net, at}, added locked before the router runs.
TRACKS = []
VIAS = []
_fixed = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pcbroute_fixed.json')
if os.path.exists(_fixed):
    _f = json.load(open(_fixed))
    TRACKS = [t for t in _f['tracks'] if t['net'] in CRITICAL]
    VIAS = [v for v in _f['vias'] if v['net'] in CRITICAL]
