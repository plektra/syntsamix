# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card trial floorplan: does every part fit on 33 x 318 mm, and where do the headers and the meter land?

Design coordinates: d = distance from the card's front edge (0..318 mm, the fader end is the front), u = position
across the card seen from above with the front toward the player (0 = left edge, 33 = right edge). On the KiCad
sheet x = X0 + d, y = Y0 + u (the player's view turned a quarter clockwise, not mirrored).

The panel controls, the chain headers and the hand-set underside parts are placed by hand (FIX: the shaft, plunger
or header centre). Everything else is placed by a simple connectivity placer: ICs go to the free spot nearest
their anchor (IC), each decoupling capacitor to its IC's supply pin, then the part with the most connections to
placed parts goes to the free spot nearest the pads it connects to, until nothing is left. Test pads go on the
underside. Courtyards never overlap; a through-hole pad blocks the other side too.

It is a trial, not the final placement: it shows how full the card is and gives a starting point.

Usage (KiCad's Python, it needs pcbnew):
  <KiCad python> floorplan.py [--0603] [--cans4] [--regsmall] [--twosided | --stack [--gap=2.54]]
    --0603      every 0805 resistor and capacitor as 0603
    --cans4     the 10 uF electrolytics in 4 x 5.4 mm cans instead of 5 x 5.4
    --regsmall  less copper kept free around the regulator tabs
    --twosided  chip resistors and capacitors on the underside (breaks decision 121 and Economic PCBA)
Writes build/floorplan<flags>.json (positions) and -top.svg / -under.svg (drawings).

Result 2026-12-05: --twosided places all 423 parts (top 61 % covered), 12 cans underneath; placement.py takes it
from there. Result 2026-11-23 (STATUS.md): with every SMD part on the top side 33 to 38 parts find no place within 90 mm of
their circuit, in 0805 and in 0603, with small cans and less regulator copper; with the chips underneath
everything is placed (top 67 % covered, 4 mm cans).
Two-board stack (--stack [--gap=mm]): the controls on an upper board, everything else on the bottom face of a
lower board on pin rows; it fits only with a 2.54 mm gap and 4 mm cans (lower face 80 % covered).
"""
import collections, json, math, os, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HERE, "..")
BUILD = os.path.join(HERE, "build")
SMALL = "--0603" in sys.argv
CANS4 = "--cans4" in sys.argv        # 10 uF electrolytics in 4 x 5.4 mm cans instead of 5 x 5.4
REGSMALL = "--regsmall" in sys.argv  # regulator copper cut to the part plus a strip (planes carry the heat)
TWOSIDED = "--twosided" in sys.argv  # chip resistors and capacitors on the underside (needs /system: decision 121)
STACK = "--stack" in sys.argv        # two boards: controls on the upper one, the rest on one face of a lower one
TAG = "".join(t for t, on in (("-0603", SMALL), ("-cans4", CANS4), ("-regsmall", REGSMALL), ("-twosided", TWOSIDED),
                              ("-stack", STACK)) if on)
TAG += next((a.replace("--gap=", "-gap") for a in sys.argv if a.startswith("--gap=")), "")
W, L = 33.0, 318.0          # card width and depth (MECHANICAL.md, strip envelope)
X0, Y0 = 50.0, 100.0        # design (d, u) -> KiCad sheet (x, y)
G = 0.25                    # placement grid
EDGE = 0.5                  # courtyard to board edge, placed parts
STD_FP = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
FP_LIBS = {"syntsamix": os.path.join(PROJ, "..", "libs", "syntsamix.pretty")}
SWAP = {"Resistor_SMD:R_0805_2012Metric": "Resistor_SMD:R_0603_1608Metric",
        "Capacitor_SMD:C_0805_2012Metric": "Capacitor_SMD:C_0603_1608Metric"}
CAN4 = {"Capacitor_SMD:CP_Elec_5x5.4": "Capacitor_SMD:CP_Elec_4x5.4"}
POWER = {"AGND", "PGND", "+15V", "-15V", "+5V", "VEE", "/Chain and power/+20V_RAW", "/Chain and power/-20V_RAW"}
GROUNDS = {"AGND", "PGND"}

# ---- panel rows: distance of each control's centre from the card's front edge (MECHANICAL.md row order) --------
FADER_D, FADER_U = 57.0, 25.5     # fader travel centre; travel 60 mm, so its top end is at d = 72
METER_U = 4.0                     # meter LED column; CLIP level with the fader's top travel end (old: decision 233 puts CLIP / -30 at d 78 / 36, enters with the re-placement), 6.0 mm pitch
ROW = dict(MUTE=108, PFL=108, ROW3=127, AUX2=151, AUX1=173, BYPASS=211, RES=211, CUTOFF=236, CVAMT=261,
           JACKS=281, LOWCUT=303, TRIM=303)   # rear rows: panel option C (decision 197)
CEN = 16.5
# ref: (d, u, rotation, side, what the point is)
FIX = {
    "RV201": (FADER_D, FADER_U, 0, "F", "mid"),
    "SW201": (ROW["MUTE"], CEN + 7, 0, "F", "origin"), "SW301": (ROW["PFL"], CEN - 7, 0, "F", "origin"),
    "SW302": (ROW["ROW3"], 5.0, 0, "F", "origin"), "SW202": (ROW["ROW3"], 16.5, 0, "F", "origin"),
    "SW303": (ROW["ROW3"], 28.0, 0, "F", "origin"),
    "RV302": (ROW["AUX2"], CEN + 6.5, 0, "F", "shaft"), "RV301": (ROW["AUX1"], CEN - 6.5, 0, "F", "shaft"),
    "SW181": (ROW["BYPASS"], CEN + 8, 0, "F", "origin"),
    "RV183": (ROW["RES"], CEN - 8, 0, "F", "shaft"), "RV181": (ROW["CUTOFF"], CEN, 0, "F", "shaft"),
    "J181": (ROW["JACKS"], CEN - 8, 270, "F", "barrel"), "J182": (ROW["JACKS"], CEN + 8, 270, "F", "barrel"),
    "RV184": (ROW["CVAMT"], CEN - 8, 0, "F", "shaft"), "SW182": (ROW["CVAMT"], CEN + 8, 0, "F", "origin"),
    "SW1": (ROW["LOWCUT"], CEN + 8, 0, "F", "origin"), "RV1": (ROW["TRIM"], CEN - 8, 0, "F", "shaft"),
    # underside headers (2026-11-24 rows): each needs a run with no control pins above its body, and the two
    # cables must not share a depth: power at the left edge between the SC SEND button and the AUX 1 pot, audio at
    # the right edge between the AUX 2 pot and the BYPASS button; input header along the card
    # between the two CV jacks (across, between the jack and TRIM rows, sits on their pins)
    "J503": (140.6, 5.0, 270, "B", "mid"), "J501": (180.0, 28.0, 270, "B", "mid"),
    # J1 (decision 214): pin field (4.24 mm) centred between the two jack courtyards (u 13.54 to 19.45), and 3 mm
    # forward of decision 205's d 282 so the body ends in front of the TRIM pot's pin at d 293.0 / u 11.0
    "J1": (279.0, 16.5, 270, "B", "mid"),
    # regulators underneath under the fader's middle, each in the middle of its copper (REG_COPPER), long axis
    # along the card ([proposed] until the heat recheck, decisions 110, 201, 204)
    "U501": (70.0, 24.6, 0, "B", "mid"), "U502": (70.0, 8.4, 0, "B", "mid"),
}
BUTTON_LED = {"SW1": "D5", "SW181": "D183", "SW182": "D186", "SW201": "D203", "SW202": "D204", "SW301": "D301", "SW302": "D302",
              "SW303": "D303"}
METER_LEDS = ["D418", "D417", "D416", "D415", "D414", "D413", "D412", "D411"]   # CLIP first (rear), -30 last
# areas kept clear: (d0, d1, u0, u1)
BEZEL = (FADER_D + 30 - 42 - 3.5, FADER_D + 30 + 3.5, METER_U - 2.5, METER_U + 2.5)     # printed meter bezel on the top side
# about 20 x 20 mm of underside copper per D2PAK tab (decision 110), the two kept apart (+15V and -20V_RAW). It
# starts at the regulator's courtyard on the pin side (the pin pads are other nets, no tab copper fits in front of
# them) and runs about 3 mm past the tab, so the capacitors at the pins sit right against the part
# (the +15V area ends 1 mm earlier: its output capacitor must fit in front of the fader's joints at d 87)
REG_COPPER = [(61.5, 81.5, 0.5, 16.3), (61.5, 80.5, 16.7, 32.5)]
# non-plated holes: name -> (d, u, diameter). The 3 mm hole under each Thonkiconn barrel (Thonk note; the footprint
# has none) and the two 1.5 mm holes for the meter bezel's pegs ([proposed]: between the end LED pairs;
# with the meter of decision 233 use d 57 and 39 instead, d 75 would land on U502)
HOLES = {"H181": (ROW["JACKS"], CEN - 8, 3.0), "H182": (ROW["JACKS"], CEN + 8, 3.0),
         "H401": (FADER_D + 30 - 3.0, METER_U, 1.5), "H402": (FADER_D + 30 - 39.0, METER_U, 1.5)}
SHROUD_GAP = 2.0               # underside SMD parts to the chain header shrouds (decision 201)
CAN_FRONT = 41.0               # no 5.4 mm can underneath in front of this: the gap to the cover is only 3 mm there
CAN_FAR = 20.0                 # a can pushed further than this on top goes underneath instead
CHIP_FAR = 25.0                # a chip part or test pad pushed further than this underneath goes on top if a nearer spot is free
# layout rules as placements (CHECKLISTS.md, "Check before layout"; decisions 210, 211): each part goes to the free
# spot nearest a pad of its anchor part (or a point), in this order, before the connectivity placer runs.
# ref: (anchor ref, pad) or (d, u). The part is turned and placed so that its pad on the anchor's net comes as
# near the anchor pad as the free room allows; the report lists the gap from that pad's centre to the anchor pad
NEAR = collections.OrderedDict([
    # ESD: TVS at the input header's signal pins and the CV IN tip, CV OUT rail diodes at the jack
    ("D6", ("J1", "3")), ("D7", ("J1", "4")), ("D8", ("J1", "9")), ("D9", ("J1", "10")),
    ("D187", ("J181", "T")), ("D188", ("J182", "T")), ("D189", ("J182", "T")), ("R192", ("D188", "2")),
    # receiver: series resistors behind the TVS, RFI capacitors at them, the 0.1 % set at the op amp
    ("R1", ("D6", "1")), ("R2", ("D7", "1")), ("R3", ("D8", "1")), ("R4", ("D9", "1")),
    ("C1", ("R1", "2")), ("C2", ("R2", "2")), ("C3", ("R3", "2")), ("C4", ("R4", "2")),
    ("R19", ("U1", "2")), ("R20", ("U1", "2")), ("R21", ("U1", "3")), ("R22", ("U1", "3")),
    ("R23", ("U1", "6")), ("R24", ("U1", "6")), ("R25", ("U1", "5")), ("R26", ("U1", "5")),
    # series resistors at the button-fed CMOS inputs
    ("R27", ("U4", "1")), ("R195", ("U108", "1")), ("R318", ("U302", "10")), ("R319", ("U303", "10")),
    ("R320", ("U304", "10")),
    # FREQ leg and offset trim resistor at each SSI2144
    ("R108", ("U101", "15")), ("R122", ("R108", "2")), ("R109", ("U101", "15")),
    ("R158", ("U102", "15")), ("R172", ("R158", "2")), ("R159", ("U102", "15")),
    # frame jumpers at their pot or the fader
    ("JP1", ("RV1", "MP")), ("JP183", ("RV181", "MP")), ("JP184", ("RV183", "MP")), ("JP185", ("RV184", "MP")),
    ("JP201", ("RV201", "MP")), ("JP302", ("RV301", "MP")), ("JP303", ("RV302", "MP")),
    # regulators: the capacitors at the pins first (LM317 input, LM337 output), then the two on the tab nets
    # (LM317 output, LM337 input), which sit at the edge of the tab's copper area
    ("C501", ("U501", "3")), ("C509", ("U502", "3")), ("C504", ("U501", "2")), ("C506", ("U502", "2")),
    # AGND-PGND capacitors: one among the rear panel controls, one at the chain headers
    ("C513", (248.0, 16.5)), ("C514", ("J503", "4")),
])
NEAR_MAX = 6.0                 # report a constrained part's pad further than this from its anchor pad
UNDER_FRONT = 41.0             # no underside parts in front of this (decision 162: 40 mm behind the front rail)
BAND_MARGIN = 15.0             # underside keep-out before and after the chain headers (decision 175)
# anchors: ICs and hand-set underside parts (d, u, side); the placer takes the nearest free spot
IC = {
    # chain and power: regulators underneath, under the fader's middle (no pins there), 5 V regulator by the header
    "U503": (114, 16, "F"),
    # input: receiver, trim stage, low-cut buffer, low-cut switch
    "U1": (292, 28, "F"), "U2": (292, 6, "F"), "U3": (272, 6, "F"), "U4": (272, 27, "F"),
    # filter: driver, cores (L left, R right), Q VCA, I-V, post gain, CV summer, bypass switch
    "U104": (250, 16.5, "F"), "U101": (234, 5, "F"), "U102": (234, 28, "F"), "U103": (223, 16.5, "F"),
    "U105": (221, 5, "F"), "U106": (200, 18, "F"), "U107": (262, 16.5, "F"), "U108": (190, 8, "F"),
    "RV101": (236, 4.5, "B"), "RV151": (236, 28.5, "B"), "RV182": (268, 22, "B"),
    "JP101": (246, 12, "B"), "JP151": (246, 21, "B"), "JP102": (226, 6, "B"), "JP152": (226, 27, "B"),
    "JP182": (226, 16.5, "B"),
    # level: fader law, control, VCA, I-V, output
    "U205": (62, 13, "F"), "U204": (72, 13, "F"), "U201": (82, 13, "F"), "U202": (92, 13, "F"), "U203": (114, 6, "F"),
    "J301": (98, 4, "B"), "J302": (98, 29, "B"),
    # routing: pre-fader buffer, bus switches left of the audio header
    "U301": (132, 18, "F"), "U302": (160, 14, "F"), "U303": (190, 18, "F"), "U304": (164, 20, "F"),
    # meter: beside the fader and in front of it
    "U401": (52, 13, "F"), "U402": (44, 13, "F"), "U403": (36, 13, "F"), "U404": (28, 13, "F"),
    "U405": (12, 10, "F"), "U406": (12, 24, "F"),
}
# SMD ICs placed after the underside opens to SMD parts (--twosided): they may sit in the header band, 2 mm from the
# shrouds (decision 201). Empty on the card as drawn; hpf_trial.py fills it
IC_LATE = {}
# parts with no signal connection of their own: a target by hand
MANUAL = {"C501": (118, 12), "C506": (118, 22), "C504": (58, 13), "C509": (80, 13), "C512": (112, 26),
          "D501": (116, 6), "D503": (116, 28), "D505": (56, 16), "D506": (82, 16), "D507": (150, 12),
          "R505": (150, 12), "JP301": (166, 20), "Q301": (112, 4)}
SHEET_ANCHOR = {"Input": (285, 16), "Filter": (235, 16), "Level": (80, 13), "Routing": (160, 16), "Meter": (35, 13),
                "Chain and power": (100, 16)}

# ---- two-board stack (--stack) ---------------------------------------------------------------------------------
# Upper board: the controls and their LEDs, hung from the panel as before (PCB top 10.0 mm under the panel).
# Lower board: every other part on its bottom face (one-sided assembly), GAP below the upper board on pin rows.
# Inside height under the panel: 20 mm at the front rail's inner face, rising 0.105 mm per mm (about 6 degrees,
# MECHANICAL.md: 40 mm at 190 mm); the card's front edge is 1 mm behind the rail face; 3 mm kept to the cover.
GAP = next((float(a.split("=")[1]) for a in sys.argv if a.startswith("--gap=")), 6.0)   # between the boards
LOWER_FACE = 10.0 + 1.6 + GAP + 1.6      # lower board's bottom face, below the panel underside


def first_d(height):
    """Smallest d at which a part this tall fits under the lower board."""
    return (LOWER_FACE + height + 3.0 - 20.0) / 0.105 - 1.0


MAIN_START = math.ceil(first_d(5.4))     # SMD parts up to the 5.4 mm cans
HAND_START = math.ceil(first_d(10.1))    # 3296W trimmers (10.03 mm), jumper headers with their jumpers
CHAIN_START = math.ceil(first_d(15.0))   # chain header with socket and cable (estimate, check the Wuerth drawings)
if STACK:
    CONTROL = {r for r, v in FIX.items() if v[3] == "F" and not r.startswith("U")} | set(BUTTON_LED.values()) | set(METER_LEDS)
    # zones along the lower board, front to rear: meter, level, regulators, chain headers with the power parts and
    # the routing beside them, input header and input stage, filter (its hand-set parts behind the header band)
    m = MAIN_START; c = CHAIN_START + 1.0; e = c + 72.0; f = e + 28.0; sp = L - f
    FIX.update({"J503": (c + 9.5, 5.0, 270, "B", "mid"), "J501": (c + 45.5, 5.0, 270, "B", "mid"),
                "J1": (e + 13.0, 5.0, 270, "B", "mid"),
                "U501": (c - 12.0, 24.4, 0, "B", "mid"), "U502": (c - 12.0, 8.6, 0, "B", "mid")})
    REG_COPPER = [(c - 23.0, c - 1.0, 0.5, 16.3), (c - 23.0, c - 1.0, 16.7, 32.5)]
    UNDER_FRONT = HAND_START
    # pin rows between the boards (2.54 mm): (d0, d1, u0, u1) kept free on both boards; 2 x 13 and 1 x 11 beside
    # the single buttons for the front controls and the meter, 1 x 15 on each edge further back
    PIN_ROWS = [(77.0, 110.0, 0.5, 5.6), (81.0, 109.0, 30.0, 32.5),
                (max(252.0, e + 26.0), max(252.0, e + 26.0) + 38.0, 0.5, 3.0), (185.0, 223.0, 30.0, 32.5)]
    IC = {
        "U401": (m + 4, 8, "B"), "U402": (m + 4, 17, "B"), "U403": (m + 4, 26, "B"), "U404": (m + 14, 8, "B"),
        "U405": (m + 16, 20, "B"), "U406": (m + 25, 10, "B"),
        "U204": (c - 55, 8, "B"), "U205": (c - 58, 24, "B"), "U201": (c - 46, 10, "B"), "U202": (c - 46, 24, "B"),
        "U203": (c - 36, 24, "B"), "J301": (c - 32, 8, "B"), "J302": (c - 32, 28, "B"),
        "U503": (c + 8, 28, "B"),
        "U301": (c + 20, 24, "B"), "U302": (c + 32, 15, "B"), "U303": (c + 44, 15, "B"), "U304": (c + 56, 15, "B"),
        "U4": (e + 8, 15, "B"), "U3": (e + 6, 26, "B"), "U2": (e + 16, 26, "B"), "U1": (e + 20, 15, "B"),
        "U108": (f + 6, 28, "B"), "U104": (f + 8, 17, "B"), "JP101": (f + 0.12 * sp, 8, "B"), "JP151": (f + 0.12 * sp, 24, "B"),
        "U101": (f + 0.3 * sp, 12, "B"), "U102": (f + 0.3 * sp, 22, "B"),
        "RV101": (f + 0.3 * sp, 5, "B"), "RV151": (f + 0.3 * sp, 28, "B"),
        "U103": (f + 0.5 * sp, 17, "B"), "JP102": (f + 0.5 * sp, 8, "B"), "JP152": (f + 0.5 * sp, 26, "B"),
        "U105": (f + 0.62 * sp, 8, "B"), "U106": (f + 0.62 * sp, 26, "B"),
        "U107": (f + 0.85 * sp, 16, "B"), "JP182": (f + 0.85 * sp, 6, "B"), "RV182": (f + 0.85 * sp, 27, "B"),
    }
    MANUAL = {"C501": (c + 4, 14), "C506": (c + 4, 22), "C504": (c - 26, 24), "C509": (c - 26, 9), "C512": (c + 14, 28),
              "D501": (c + 1, 14), "D503": (c + 1, 22), "D505": (c - 27, 16), "D506": (c - 27, 18),
              "D507": (c + 61, 24), "R505": (c + 61, 24), "JP301": (c + 36, 24), "Q301": (c + 51, 24)}
    SHEET_ANCHOR = {"Input": (e + 12, 20), "Filter": (f + 0.5 * sp, 16), "Level": (c - 46, 16), "Routing": (c + 40, 22),
                    "Meter": (m + 14, 16), "Chain and power": (c - 5, 16)}
else:
    CONTROL = set()


# ---- schematic ---------------------------------------------------------------------------------------------------
def netlist():
    with tempfile.TemporaryDirectory() as t:
        out = os.path.join(t, "n.xml")
        subprocess.run(["/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli", "sch", "export", "netlist",
                        "--format", "kicadxml", "-o", out, os.path.join(PROJ, "channel-card.kicad_sch")],
                       capture_output=True, check=True)
        return ET.parse(out).getroot()


ROOT = netlist()
FPID, SHEET, VALUE = {}, {}, {}
for c in ROOT.iter("comp"):
    r = c.get("ref"); f = c.findtext("footprint")
    f = SWAP.get(f, f) if SMALL else f
    FPID[r] = CAN4.get(f, f) if CANS4 else f
    SHEET[r] = c.find("sheetpath").get("names").strip("/"); VALUE[r] = c.findtext("value")
PIN_NET, NET_PINS = collections.defaultdict(dict), collections.defaultdict(list)
for net in ROOT.iter("net"):
    for n in net.iter("node"):
        PIN_NET[n.get("ref")][n.get("pin")] = net.get("name"); NET_PINS[net.get("name")].append((n.get("ref"), n.get("pin")))


def chip(ref):
    return FPID[ref].split(":")[1][:6] in ("R_0805", "R_0603", "C_0805", "C_0603", "C_1206") or ("--diodes" in sys.argv and "SOD-123" in FPID[ref])


def signal(net):
    return net not in POWER and not net.startswith("unconnected-") and len(NET_PINS[net]) <= 14


# ---- footprint geometry (from pcbnew, so the board step places exactly what was checked) -----------------------
_G = {}
SCRATCH = pcbnew.CreateEmptyBoard()   # Flip needs the footprint on a board


def load(fpid):
    lib, name = fpid.split(":")
    return pcbnew.FootprintLoad(FP_LIBS.get(lib, os.path.join(STD_FP, lib + ".pretty")), name)


def orient(fp, pos, rot, side):
    """The one place that turns a library footprint into a placed one (also used by the board step)."""
    fp.SetPosition(pos)
    if side == "B":
        fp.Flip(pos, pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    fp.SetOrientationDegrees(rot)


def geom(fpid, rot, side):
    """Courtyard box (x0, x1, y0, y1) and pads {number: [(x, y, box, through-hole)]} relative to the origin, mm."""
    k = (fpid, rot, side)
    if k not in _G:
        fp = load(fpid); SCRATCH.Add(fp); orient(fp, pcbnew.VECTOR2I(0, 0), rot, side)
        fp.BuildCourtyardCaches()
        b = fp.GetCourtyard(pcbnew.B_CrtYd if side == "B" else pcbnew.F_CrtYd).BBox()
        pads = collections.defaultdict(list); boxes = []
        for p in fp.Pads():
            pb = p.GetBoundingBox()
            box = (pb.GetLeft() / 1e6, pb.GetRight() / 1e6, pb.GetTop() / 1e6, pb.GetBottom() / 1e6); boxes.append(box)
            pads[p.GetNumber()].append((p.GetPosition().x / 1e6, p.GetPosition().y / 1e6, box,
                                        p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)))
        cy = (b.GetLeft() / 1e6, b.GetRight() / 1e6, b.GetTop() / 1e6, b.GetBottom() / 1e6)
        if b.GetWidth() <= 0:   # no courtyard drawn: the pads
            cy = (min(x[0] for x in boxes) - 0.25, max(x[1] for x in boxes) + 0.25,
                  min(x[2] for x in boxes) - 0.25, max(x[3] for x in boxes) + 0.25)
        _G[k] = (cy, dict(pads))
    return _G[k]


def anchor_point(fpid, rot, side, what):
    cy, pads = geom(fpid, rot, side)
    if what == "origin":
        return 0.0, 0.0
    if what == "shaft":      # Alpha RD901F/RD902F: between the two bracket slots
        a, b = pads["MP"][0], pads["MP"][1]; return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if what == "barrel":     # PJ398SM: 6.48 mm from the sleeve pad toward the tip pad (Thonk drawing)
        s, t = pads["S"][0], pads["T"][0]; k = 6.48 / math.hypot(t[0] - s[0], t[1] - s[1])
        return s[0] + (t[0] - s[0]) * k, s[1] + (t[1] - s[1]) * k
    return (cy[0] + cy[1]) / 2, (cy[2] + cy[3]) / 2     # "mid": courtyard centre


# ---- occupancy -------------------------------------------------------------------------------------------------
ND, NU = int(round(L / G)), int(round(W / G))


class Grid:
    def __init__(self):
        self.r = [bytearray(NU) for _ in range(ND)]

    @staticmethod
    def cells(b):
        return (max(0, int(math.floor(b[0] / G + 1e-6))), min(ND, int(math.ceil(b[1] / G - 1e-6))),
                max(0, int(math.floor(b[2] / G + 1e-6))), min(NU, int(math.ceil(b[3] / G - 1e-6))))

    def mark(self, b):
        a, e, c, f = self.cells(b)
        for i in range(a, e):
            self.r[i][c:f] = b"\x01" * (f - c)

    def free(self, b):
        if b[0] < EDGE - 1e-6 or b[1] > L - EDGE + 1e-6 or b[2] < EDGE - 1e-6 or b[3] > W - EDGE + 1e-6:
            return False
        a, e, c, f = self.cells(b)
        for i in range(a, e):
            if self.r[i].find(1, c, f) >= 0:
                return False
        return True

    def used(self):
        return sum(sum(r) for r in self.r) * G * G


GRID = {"F": Grid(), "B": Grid()}
PL = {}          # ref -> (d, u of the footprint origin, rotation, side)
PAD = {}         # ref -> {pin: (d, u)}
BOX = {}         # ref -> courtyard box
MOVED = {}       # ref -> distance from its target to where it went
NEAR_DIST = {}   # ref -> distance from a NEAR part's pad to its anchor pad
R_MAX = 90.0
OFFS = sorted(((i * G, j * G) for i in range(-int(R_MAX / G), int(R_MAX / G) + 1) for j in range(-NU, NU + 1)
               if math.hypot(i * G, j * G) <= R_MAX), key=lambda o: o[0] ** 2 + o[1] ** 2)


def put(ref, d, u, rot, side, check=True):
    cy, pads = geom(FPID[ref], rot, side)
    box = (d + cy[0], d + cy[1], u + cy[2], u + cy[3])
    if check and not GRID[side].free(box):
        return False
    other = GRID["B" if side == "F" else "F"]
    if check and not STACK:     # a through-hole joint must not land in a part already on the other side
        for plist in pads.values():
            for (x, y, pb, tht) in plist:
                if tht and not other.free((d + pb[0] - 0.4, d + pb[1] + 0.4, u + pb[2] - 0.4, u + pb[3] + 0.4)):
                    return False
    GRID[side].mark(box)
    for plist in pads.values():
        for (x, y, pb, tht) in plist:
            if tht and not STACK:   # the joint and the lead end on the other side
                other.mark((d + pb[0] - 0.4, d + pb[1] + 0.4, u + pb[2] - 0.4, u + pb[3] + 0.4))
    PL[ref] = (round(d, 3), round(u, 3), rot, side); BOX[ref] = box
    PAD[ref] = {n: (d + pl[0][0], u + pl[0][1]) for n, pl in pads.items()}
    return True


def spot(ref, target, side, rot, dmin=0.0):
    """Origin of the free spot nearest the target for the courtyard centre, or None."""
    cy, _ = geom(FPID[ref], rot, side)
    cx, cyy = (cy[0] + cy[1]) / 2, (cy[2] + cy[3]) / 2
    hd, hu = (cy[1] - cy[0]) / 2, (cy[3] - cy[2]) / 2
    td, tu = round(target[0] / G) * G, round(target[1] / G) * G
    g = GRID[side]; other = GRID["B" if side == "F" else "F"]
    tht = [pb for pl in geom(FPID[ref], rot, side)[1].values() for (x, y, pb, t) in pl if t]
    for od, ou in OFFS:
        d, u = td + od, tu + ou
        if u - hu < EDGE or u + hu > W - EDGE or d - hd < max(EDGE, dmin) or d + hd > L - EDGE:
            continue
        i, j = int(d / G), int(u / G)
        if g.r[min(i, ND - 1)][min(j, NU - 1)]:
            continue
        if g.free((d - hd, d + hd, u - hu, u + hu)):
            if tht and not STACK and not all(other.free((d - cx + b[0] - 0.4, d - cx + b[1] + 0.4, u - cyy + b[2] - 0.4,
                                                         u - cyy + b[3] + 0.4)) for b in tht):
                continue        # a joint would land in a part on the other side
            return d - cx, u - cyy, math.hypot(od, ou)
    return None


def pin_targets(ref):
    """pin -> centroid of the placed pads on its (signal) net."""
    out = {}
    for pin, net in PIN_NET[ref].items():
        if not signal(net):
            continue
        pts = [PAD[r][p] for r, p in NET_PINS[net] if r != ref and r in PAD and p in PAD[r] and r not in CONTROL]
        if pts:
            out[pin] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    return out


def is_can(ref):
    return "CP_Elec" in FPID[ref]


def place(ref, target, side="F", rots=(0, 90, 180, 270), dmin=0.0, far=None):
    """Nearest free spot; among the rotations the one with the shortest connections. With far: only a spot
    nearer than that counts."""
    tg = pin_targets(ref); best = None
    for rot in rots:
        s = spot(ref, target, side, rot, dmin)
        if s is not None and far is not None and s[2] > far:
            s = None
        if s is None:
            continue
        _, pads = geom(FPID[ref], rot, side)
        wire = sum(math.hypot(s[0] + pads[p][0][0] - t[0], s[1] + pads[p][0][1] - t[1]) for p, t in tg.items() if p in pads)
        cost = s[2] * max(1, len(tg)) + wire
        if best is None or cost < best[0] - 1e-6:
            best = (cost, s, rot)
    if best is None:
        return False
    _, s, rot = best
    put(ref, s[0], s[1], rot, side); MOVED[ref] = s[2]
    return True


# ---- the run ---------------------------------------------------------------------------------------------------
def run():
    failed = []
    # 1. fixed parts
    for ref, (d, u, rot, side, what) in FIX.items():
        ax, ay = anchor_point(FPID[ref], rot, side, what)
        put(ref, d - ax, u - ay, rot, side, check=False)
    for ref, v in FIX.items():      # an underside part's body must not sit on a top part's through-hole joints
        if v[3] != "B":
            continue
        b = BOX[ref]
        for r2, v2 in FIX.items():
            if v2[3] == "F":
                for pl in geom(FPID[r2], v2[2], "F")[1].values():
                    for (x, y, pb, tht) in pl:
                        px, py = PL[r2][0], PL[r2][1]
                        if tht and b[0] < px + pb[1] and px + pb[0] < b[1] and b[2] < py + pb[3] and py + pb[2] < b[3]:
                            print(f"conflict: {ref} body over a pin of {r2} at d {px + x:.1f} u {py + y:.1f}")
    for sw, led in BUTTON_LED.items():      # LED behind each plunger, lying across the card
        d, u = FIX[sw][0], FIX[sw][1]
        ax, ay = anchor_point(FPID[led], 90, "F", "mid"); put(led, d + 5.9 - ax, u - ay, 90, "F", check=False)
    for i, led in enumerate(METER_LEDS):
        ax, ay = anchor_point(FPID[led], 90, "F", "mid"); put(led, FADER_D + 30 - 6.0 * i - ax, METER_U - ay, 90, "F", check=False)
    GRID["F"].mark(BEZEL)
    for b in REG_COPPER:
        GRID["B"].mark(b)
    for d, u, dia in HOLES.values():
        for g in GRID.values():
            g.mark((d - dia / 2 - 0.5, d + dia / 2 + 0.5, u - dia / 2 - 0.5, u + dia / 2 + 0.5))
    if STACK:
        GRID["B"].mark((0, MAIN_START, 0, W))
        for b in PIN_ROWS:
            GRID["B"].mark(b)
            if not GRID["F"].free(b):
                print("pin row over a control:", b)
    hd = [BOX["J503"], BOX["J501"]]
    band = (min(b[0] for b in hd) - BAND_MARGIN, max(b[1] for b in hd) + BAND_MARGIN, 0, W)
    keep = Grid(); keep.r = [bytearray(r) for r in GRID["B"].r]
    GRID["B"].mark(band); GRID["B"].mark((0, UNDER_FRONT, 0, W))
    # 2. ICs and hand-set parts at their anchors
    order = sorted(IC, key=lambda r: r.startswith("U")) if STACK else list(IC)   # stack: hand-set parts first
    for ref in order:
        if STACK and ref.startswith("U") and GRID["B"] is not keep:   # ICs may sit in the header band
            for r2, v in PL.items():
                if v[3] == "B":
                    keep.mark(BOX[r2])
            GRID["B"] = keep
        d, u, side = IC[ref]
        if not place(ref, (d, u), side, rots=(0, 90, 180, 270)):
            failed.append(ref)
    if TWOSIDED:   # chip parts may sit in the header band and at the front: they are lower than the socket
        for ref, (d, u, rot, side) in PL.items():
            if side == "B":
                b = BOX[ref]; g = SHROUD_GAP if ref in ("J501", "J503") else 0.0
                keep.mark((b[0] - g, b[1] + g, b[2] - g, b[3] + g))
        for ref, (d, u, rot, side) in PL.items():
            if side == "F":
                for pl in geom(FPID[ref], rot, side)[1].values():
                    for (x, y, pb, t) in pl:
                        if t:
                            keep.mark((d + pb[0] - 0.4, d + pb[1] + 0.4, u + pb[2] - 0.4, u + pb[3] + 0.4))
        GRID["B"] = keep
        for ref, (d, u, side) in IC_LATE.items():
            if not place(ref, (d, u), side):
                failed.append(ref)
    # 2b. the layout rules (NEAR): the side and rotation that bring the part's pad nearest the anchor pad, the top
    # first when equal
    for ref, a in NEAR.items():
        point = isinstance(a[0], float)
        t = a if point else PAD[a[0]][a[1]]
        if point:
            ab = (t[0], t[0], t[1], t[1])
        else:   # the anchor pad's box on the board
            ad, au, arot, aside = PL[a[0]]; pb = geom(FPID[a[0]], arot, aside)[1][a[1]][0][2]
            ab = (ad + pb[0], ad + pb[1], au + pb[2], au + pb[3])
        pad = next(p for p, n in PIN_NET[ref].items() if point or n == PIN_NET[a[0]].get(a[1]))
        sides = ("F", "B") if TWOSIDED else ("F",)   # all of them are SMD parts of at most 5.4 mm
        cand = []
        for sd in sides:
            for rot in (0, 90, 180, 270):
                cy, pads = geom(FPID[ref], rot, sd)
                ox, oy = pads[pad][0][0] - (cy[0] + cy[1]) / 2, pads[pad][0][1] - (cy[2] + cy[3]) / 2
                s = spot(ref, (t[0] - ox, t[1] - oy), sd, rot, CAN_FRONT if sd == "B" and is_can(ref) else 0.0)
                if s is not None:
                    px, py = s[0] + pads[pad][0][0], s[1] + pads[pad][0][1]
                    gap = math.hypot(max(ab[0] - px, 0, px - ab[1]), max(ab[2] - py, 0, py - ab[3]))
                    cand.append((round(gap, 1), sd != "F", rot, s, sd, gap))
        if not cand:
            failed.append(ref); continue
        _, _, rot, s, sd, gap = min(cand)
        put(ref, s[0], s[1], rot, sd); MOVED[ref] = s[2]; NEAR_DIST[ref] = gap
    # 3. decoupling capacitors: each to a supply pin of an IC on its own sheet
    count = collections.Counter()
    todo = [r for r in FPID if r not in PL]
    for ref in sorted(todo):
        nets = set(PIN_NET[ref].values())
        if not (ref.startswith("C") and VALUE[ref].startswith("100n") and nets <= POWER and len(nets) == 2):
            continue
        rail = next(iter(nets - GROUNDS), None)
        cands = [(count[(ic, rail)], ic, pin) for ic in PL if ic.startswith("U") and SHEET[ic] == SHEET[ref]
                 for pin, net in PIN_NET[ic].items() if net == rail]
        if not cands:
            continue
        _, ic, pin = min(cands); count[(ic, rail)] += 1
        if not place(ref, PAD[ic][pin], "B" if TWOSIDED or STACK else "F", rots=(0, 90)):
            failed.append(ref)
    # 4. manual targets
    for ref, t in MANUAL.items():
        if ref not in PL and not place(ref, t, "B" if STACK else "F", rots=(0, 90)):
            failed.append(ref)
    # 5. the rest, most connected first
    def area(ref):
        cy = geom(FPID[ref], 0, "F")[0]; return (cy[1] - cy[0]) * (cy[3] - cy[2])
    rest = [r for r in FPID if r not in PL and r not in failed]
    big = [r for r in rest if area(r) > 15 and not r.startswith("TP")]   # electrolytics, diodes: before the chips
    for todo in (big, [r for r in rest if r not in big]):
      while todo:
        best = None
        for ref in todo:
            tg = pin_targets(ref)
            n = len([p for p, net in PIN_NET[ref].items() if signal(net)])
            score = (len(tg) / n if n else 0, len(tg))
            if best is None or score > best[0]:
                best = (score, ref, tg)
        score, ref, tg = best
        if tg:
            t = (sum(p[0] for p in tg.values()) / len(tg), sum(p[1] for p in tg.values()) / len(tg))
        else:
            t = SHEET_ANCHOR[SHEET[ref]]
        side = "B" if ref.startswith("TP") or STACK or (TWOSIDED and chip(ref)) else "F"
        if ref.startswith("TP") and not tg:      # a ground test pad: near its sheet, off the header band
            net = next(iter(PIN_NET[ref].values()))
            pts = [PAD[r][p] for r, p in NET_PINS[net] if r in PAD and SHEET[r] == SHEET[ref] and p in PAD[r]]
            if pts:
                t = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        rots = (0,) if ref.startswith("TP") else (0, 90, 180, 270)
        if TWOSIDED and is_can(ref):   # a can with no room near its circuit on top goes underneath (decision 201)
            ok = place(ref, t, "F", rots, far=CAN_FAR) or place(ref, t, "B", rots, dmin=CAN_FRONT) or place(ref, t, "F", rots)
        elif TWOSIDED and side == "B" and (chip(ref) or ref.startswith("TP")):
            # a chip part or a test pad with no room underneath near its circuit: the top
            ok = place(ref, t, "B", rots, far=CHIP_FAR) or place(ref, t, "F", rots, far=CHIP_FAR) or place(ref, t, "B", rots)
        else:
            ok = place(ref, t, side, rots)
        if not ok:
            failed.append(ref)
        todo.remove(ref)
    return failed, band


def hpwl():
    tot = 0.0; worst = []
    for net, pins in NET_PINS.items():
        if not signal(net):
            continue
        pts = [PAD[r][p] for r, p in pins if r in PAD and p in PAD[r] and r not in CONTROL]
        if len(pts) > 1:
            w = max(p[0] for p in pts) - min(p[0] for p in pts) + max(p[1] for p in pts) - min(p[1] for p in pts)
            tot += w; worst.append((w, net))
    return tot, sorted(worst, reverse=True)[:12]


COLOUR = {"Input": "#4c78a8", "Filter": "#e45756", "Level": "#54a24b", "Routing": "#b279a2", "Meter": "#f58518",
          "Chain and power": "#9d755d"}


def svg(band):
    """Two drawings (top, underside), each cut into three strips of 106 mm so the picture stays readable."""
    S = 9.0; SEG = 106.0; RH = (W + 7) * S
    for side in "FB":
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{(SEG + 4) * S:.0f}" height="{3 * RH + 16:.0f}" '
               f'font-family="Helvetica" font-size="9"><rect width="100%" height="100%" fill="white"/>']
        for k in range(3):
            d0 = k * SEG; oy = 16 + k * RH
            X = lambda d: (d - d0 + 2) * S
            Y = lambda u: oy + u * S
            out.append(f'<svg x="0" y="{oy - 14}" width="{(SEG + 4) * S}" height="{RH}"><g transform="translate(0,{14 - oy})">')
            out.append(f'<rect x="{X(0)}" y="{Y(0)}" width="{L * S}" height="{W * S}" fill="#f4f4f0" stroke="black"/>')
            out.append(f'<text x="{X(d0)}" y="{oy - 3}" font-size="11">{("control board" if STACK else "top") if side == "F" else ("lower board, seen through it" if STACK else "underside, seen through the board")}'
                       f', d {d0:.0f} to {d0 + SEG:.0f} mm from the front; {"0603" if SMALL else "0805"} passives</text>')
            zones = [BEZEL] if side == "F" else [band, (0, UNDER_FRONT, 0, W)] + REG_COPPER
            if STACK:
                zones = [BEZEL] + PIN_ROWS if side == "F" else [band, (0, UNDER_FRONT, 0, W), (0, MAIN_START, 0, W)] + REG_COPPER + PIN_ROWS
            for b in zones:
                out.append(f'<rect x="{X(b[0])}" y="{Y(b[2])}" width="{(b[1] - b[0]) * S}" height="{(b[3] - b[2]) * S}" fill="#ddd" stroke="#999" stroke-dasharray="3"/>')
            for ref, (d, u, rot, sd) in PL.items():
                b = BOX[ref]
                if b[1] < d0 - 2 or b[0] > d0 + SEG + 2:
                    continue
                if sd == side:
                    out.append(f'<rect x="{X(b[0]):.1f}" y="{Y(b[2]):.1f}" width="{(b[1] - b[0]) * S:.1f}" height="{(b[3] - b[2]) * S:.1f}" '
                               f'fill="{COLOUR[SHEET[ref]]}" fill-opacity="{0.35 if ref in FIX else 0.8}" stroke="black" stroke-width="0.4"/>')
                    if (b[1] - b[0]) * (b[3] - b[2]) > 20 or ref.startswith("TP"):
                        out.append(f'<text x="{X((b[0] + b[1]) / 2):.1f}" y="{Y((b[2] + b[3]) / 2) + 3:.1f}" text-anchor="middle">{ref}</text>')
                elif not STACK:   # through-hole pads of the other side's parts
                    _, pads = geom(FPID[ref], rot, sd)
                    for pl in pads.values():
                        for (x, y, pb, tht) in pl:
                            if tht:
                                out.append(f'<circle cx="{X(d + x):.1f}" cy="{Y(u + y):.1f}" r="{0.8 * S}" fill="#888"/>')
            for d, u, dia in HOLES.values():
                out.append(f'<circle cx="{X(d):.1f}" cy="{Y(u):.1f}" r="{dia / 2 * S:.1f}" fill="white" stroke="black"/>')
            for dd in range(int(d0), int(min(L, d0 + SEG)) + 1, 10):
                out.append(f'<text x="{X(dd)}" y="{Y(W) + 11}" text-anchor="middle">{dd}</text>')
            out.append("</g></svg>")
        out.append("</svg>")
        os.makedirs(BUILD, exist_ok=True)
        open(os.path.join(BUILD, f"floorplan{TAG}-{'top' if side == 'F' else 'under'}.svg"), "w").write("\n".join(out))


if __name__ == "__main__":
    failed, band = run()
    os.makedirs(BUILD, exist_ok=True)
    json.dump({"placed": PL, "small": SMALL, "holes": HOLES}, open(os.path.join(BUILD, f"floorplan{TAG}.json"), "w"), indent=0)
    svg(band)
    tot, worst = hpwl()
    top = GRID["F"].used()
    print(f"underside used {GRID['B'].used():.0f} mm2 (keep-outs counted unless --twosided)")
    far = sorted(((v, r) for r, v in MOVED.items()), reverse=True)[:15]
    print(f"{'0603' if SMALL else '0805'}{TAG}: {len(PL)} of {len(FPID)} placed, not placed: {failed}")
    print(f"top side used {top:.0f} of {W * L:.0f} mm2 ({100 * top / (W * L):.0f} %), free {W * L - top:.0f} mm2")
    print(f"signal net half-perimeter total {tot:.0f} mm")
    print("longest nets:", ", ".join(f"{n} {w:.0f}" for w, n in worst))
    print("pushed furthest from target:", ", ".join(f"{r} {v:.0f}" for v, r in far))
    print("headers: " + "; ".join(f"{r} pin 1 at d {PAD[r]['1'][0]:.2f} u {PAD[r]['1'][1]:.2f}, pin 2 at d {PAD[r]['2'][0]:.2f} u {PAD[r]['2'][1]:.2f}, "
                                  f"body d {BOX[r][0]:.1f}..{BOX[r][1]:.1f}" for r in ("J503", "J501", "J1")))
    print(f"underside keep-out band d {band[0]:.1f}..{band[1]:.1f}")
    print("cans underneath:", sorted(r for r, v in PL.items() if v[3] == "B" and is_can(r)) or "none")
    off = sorted(((v, r) for r, v in NEAR_DIST.items() if v > NEAR_MAX), reverse=True)
    print("layout rules, pad to anchor pad in mm: " + ", ".join(f"{r} {v:.1f}" for r, v in NEAR_DIST.items()))
    print(f"layout rules: {len(NEAR_DIST)} of {len(NEAR)} parts placed by rule, pad to anchor at most "
          f"{max(NEAR_DIST.values()):.1f} mm; over {NEAR_MAX:.0f} mm: " + (", ".join(f"{r} {v:.1f}" for v, r in off) or "none"))
    if STACK:
        cross = [n for n, pins in NET_PINS.items() if not n.startswith("unconnected-")
                 and any(r in CONTROL for r, _ in pins) and any(r not in CONTROL for r, _ in pins)]
        sup = [n for n in cross if n in POWER]
        low = W * (L - MAIN_START); usedlow = GRID["B"].used() - W * MAIN_START
        print(f"stack: gap {GAP} mm, lower board from d {MAIN_START} (SMD), hand-set parts from d {HAND_START}, chain headers from d {CHAIN_START}")
        print(f"lower board {low:.0f} mm2, covered {usedlow:.0f} mm2 ({100 * usedlow / low:.0f} %) with pin rows and regulator copper")
        print(f"nets between the boards: {len(cross)} ({len(cross) - len(sup)} signals, supplies {sorted(sup)}); pin places kept: "
              f"{sum((int(max(b[1] - b[0], b[3] - b[2]) / 2.54) + 1) * (2 if min(b[1] - b[0], b[3] - b[2]) > 4 else 1) for b in PIN_ROWS)}")
        for r in ("J503", "J501", "J1", "RV101", "RV151", "RV182", "J301", "J302", "JP101", "JP182"):
            print(f"  {r}: d {BOX[r][0]:.1f}..{BOX[r][1]:.1f}, u {BOX[r][2]:.1f}..{BOX[r][3]:.1f}")
