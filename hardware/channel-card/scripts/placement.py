# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card placement: the positions in placement.csv, their checks, and the board file.

placement.csv is the source of the placement: one row per part with the footprint origin in the design
coordinates of floorplan.py (d = mm from the card's front edge, u = mm from its left edge seen from above), the
rotation and the side (F top, B underside). On the KiCad sheet x = X0 + d, y = Y0 + u. The geometry (footprints,
courtyards, the panel positions in FIX, the holes) comes from floorplan.py, so the board holds exactly what the
trial placement checked.

Usage (KiCad's Python, it needs pcbnew; KiCad closed for --apply and --pull):
  <KiCad python> placement.py            check placement.csv: parts against the schematic, the board edge, courtyards,
                                         the other side's through-hole joints, the holes, the panel positions
  <KiCad python> placement.py --seed     write placement.csv from build/floorplan-twosided.json (run
                                         floorplan.py --twosided first); this drops positions moved by hand
  <KiCad python> placement.py --apply    write the outline, 6 copper layers, the holes and every footprint into
                                         channel-card.kicad_pcb (tracks and zones already there are kept)
  <KiCad python> placement.py --pull     read the positions back from the board into placement.csv, after parts
                                         were moved in KiCad
  <KiCad python> placement.py --add      a routed board gets new parts: every part of the schematic that is not in
                                         placement.csv and has a rule in floorplan.py's NEAR goes to the free spot
                                         nearest its anchor pad, clear of the parts and of the copper on the board;
                                         nothing else moves (then --apply, and the routing build with the old routes)
"""
import collections, csv, json, math, os, re, sys
import pcbnew
import floorplan as F

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "channel-card.kicad_pcb")
CSV = os.path.join(HERE, "placement.csv")
SEED = os.path.join(HERE, "build", "floorplan-twosided.json")
EPS = 1e-3
JOINT = 0.4                     # kept free around a through-hole joint on the other side (as floorplan.py)
HEADER_DRILL = {"J501": 1.1, "J503": 1.1}   # Wuerth: 1.1 +- 0.15 mm for the 0.64 mm square pins (KiCad draws 1.0)
# parts whose position is given by the panel or the frame: checked against floorplan.py's FIX
LED_AT = dict({led: (F.FIX[sw][0] + F.LED_BEHIND, F.FIX[sw][1]) for sw, led in F.BUTTON_LED.items()},
              **{led: (F.METER_TOP - 6.0 * i, F.METER_U) for i, led in enumerate(F.METER_LEDS)})


# findings the check reports but does not count, each with its reason
_PAIR = "stacked buttons 11.75 mm apart (decisions 222, 228): the two shrouds are one printed part with a shared wall"
ACCEPTED = {   # "<message as printed>": "<reason>"
    "in a shroud: D661 / SW181": _PAIR, "in a shroud: SW181 / SW601": _PAIR,
    "in a shroud: SW301 / SW201": _PAIR, "in a shroud: D203 / SW301": _PAIR,
}


def report(msg):
    if msg in ACCEPTED:
        print("accepted:", msg, "(" + ACCEPTED[msg] + ")"); return 0
    print(msg); return 1


def key(ref):
    m = re.match(r"([A-Z]+)(\d+)", ref)
    return (m.group(1), int(m.group(2)))


def read():
    with open(CSV) as f:
        return {r["ref"]: (float(r["d"]), float(r["u"]), int(r["rot"]), r["side"]) for r in csv.DictReader(f)}


def write(pl):
    with open(CSV, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["ref", "d", "u", "rot", "side"])
        for ref in sorted(pl, key=key):
            d, u, rot, side = pl[ref]
            w.writerow([ref, f"{d:.3f}", f"{u:.3f}", int(rot) % 360, side])


# Parts the trial placement packs so that a supply pad has no room for its via (the router reports the pad as
# sealed): set by hand after seeding. R208's +15V pad over a +15V finger with room behind it; R171 turned, its AGND
# pad toward the free strip in front of it.
ADJUST = {"R208": (102.75, 1.5, 180, "B"), "R171": (203.0, 1.5, 180, "B")}


def seed():
    pl = json.load(open(SEED))["placed"]
    for r, v in ADJUST.items():   # only where the spot is free in this trial placement
        trial = dict(pl); trial[r] = list(v)
        bx = boxes({k: tuple(x) for k, x in trial.items()})
        if any(k != r and bx[k][1] == bx[r][1] and hit(bx[k][0], bx[r][0]) for k in bx):
            print(f"adjustment not applied, the spot is taken: {r}")
        else:
            pl[r] = list(v)
    write({r: tuple(v) for r, v in pl.items()})
    print(f"placement.csv written from the trial placement: {len(pl)} parts")


def boxes(pl):
    """ref -> (courtyard box, side, [through-hole pad boxes]) in design coordinates."""
    out = {}
    for ref, (d, u, rot, side) in pl.items():
        cy, pads = F.geom(F.FPID[ref], rot, side)
        tht = [(d + pb[0], d + pb[1], u + pb[2], u + pb[3]) for pl_ in pads.values() for (x, y, pb, t) in pl_ if t]
        out[ref] = ((d + cy[0], d + cy[1], u + cy[2], u + cy[3]), side, tht)
    return out


def hit(a, b, m=0.0):
    return a[0] < b[1] + m - EPS and b[0] - m < a[1] - EPS and a[2] < b[3] + m - EPS and b[2] - m < a[3] - EPS


def check(pl):
    bad = 0
    missing = sorted(set(F.FPID) - set(pl), key=key); extra = sorted(set(pl) - set(F.FPID), key=key)
    if missing or extra:
        print("not in placement.csv:", missing, "not in the schematic:", extra); bad += 1
    pl = {r: v for r, v in pl.items() if r in F.FPID}
    bx = boxes(pl)
    for ref, (b, side, tht) in bx.items():
        if b[0] < F.EDGE - EPS or b[1] > F.L - F.EDGE + EPS or b[2] < F.EDGE - EPS or b[3] > F.W - F.EDGE + EPS:
            # the fader, the pots and the headers were set by the panel: their courtyards may pass the 0.5 mm margin
            if ref in F.FIX and b[0] >= -EPS and b[1] <= F.L + EPS and b[2] >= -EPS and b[3] <= F.W + EPS:
                continue
            print(f"outside: {ref} d {b[0]:.2f}..{b[1]:.2f} u {b[2]:.2f}..{b[3]:.2f}"); bad += 1
    refs = sorted(bx, key=key)
    fixed = set(F.FIX) | set(LED_AT)
    for i, a in enumerate(refs):
        A, sa, ta = bx[a]
        for b in refs[i + 1:]:
            B, sb, tb = bx[b]
            if abs(A[0] - B[0]) > 80:
                continue
            if sa == sb:
                if hit(A, B) and not (a in fixed and b in fixed):   # LEDs sit inside their button's courtyard
                    print(f"overlap ({'top' if sa == 'F' else 'underside'}): {a} / {b}"); bad += 1
            else:   # a body on a joint of the other side's through-hole part
                for (x, X, t) in ((a, B, ta), (b, A, tb)):
                    other = b if x == a else a
                    if any(hit(p, X, JOINT) for p in t):
                        bad += report(f"on a joint: {other} under a pin of {x}")
    for h, (d, u, dia) in F.HOLES.items():
        hb = (d - dia / 2 - 0.5, d + dia / 2 + 0.5, u - dia / 2 - 0.5, u + dia / 2 + 0.5)
        for ref, (b, side, tht) in bx.items():
            own = ref in ("J181", "J182") and h in ("H181", "H182")   # the hole sits under its jack's barrel
            if hit(hb, b) and not own:
                bad += report(f"on a hole: {ref} / {h}")
    for sw, bs in F.shrouds().items():   # the light shroud around each button and its LED (top side)
        for ref, (b, side, tht) in bx.items():
            if side == "F" and ref not in (sw, F.BUTTON_LED[sw]) and any(hit(s, b) for s in bs):
                bad += report(f"in a shroud: {ref} / {sw}")
    for ref, (d, u, rot, side, what) in F.FIX.items():   # the panel and header positions (MECHANICAL.md)
        ax, ay = F.anchor_point(F.FPID[ref], rot, side, what)
        got = pl.get(ref)
        if got and (abs(got[0] + ax - d) > 0.01 or abs(got[1] + ay - u) > 0.01 or got[2] != rot or got[3] != side):
            print(f"moved from its fixed position: {ref} now d {got[0] + ax:.2f} u {got[1] + ay:.2f}, fixed d {d} u {u}"); bad += 1
    for ref, (d, u) in LED_AT.items():
        ax, ay = F.anchor_point(F.FPID[ref], 90, "F", "mid"); got = pl.get(ref)
        if got and (abs(got[0] + ax - d) > 0.01 or abs(got[1] + ay - u) > 0.01):
            print(f"LED off its window: {ref} now d {got[0] + ax:.2f} u {got[1] + ay:.2f}, wanted d {d} u {u}"); bad += 1
    top = sum(1 for v in pl.values() if v[3] == "F")
    print(f"{len(pl)} parts in placement.csv ({top} top, {len(pl) - top} underside), {len(F.HOLES)} holes, {bad} problems")
    return bad


ADD_CLEAR = 0.2     # a new part's pads to the copper already on the board (the rule is 0.15 mm)
ADD_REACH = 15.0    # how far from its anchor pad a new part may go


def add(pl):
    """Incremental placement on a routed board (the direct output, decision 241, was the first): -> pl with the new
    parts. A spot is free when the courtyard clears every part on its side, the other side's through-hole joints, the
    holes, the shrouds, the bezel, the regulator copper and the underside rules, when the pads clear the tracks of
    other nets on their layer and every via (no via in a pad), and when the pads of a net in pcbroute_rules.py's
    APART keep its distance from the other group's pads and copper. No track gives way: the old routes stay."""
    import pcbroute_rules as rr
    rules = collections.OrderedDict(list(F.NEAR_FIRST.items()) + list(F.NEAR.items()))
    new = [r for r in rules if r in F.FPID and r not in pl]
    left = sorted(set(F.FPID) - set(pl) - set(new), key=key)
    if left:
        print("no rule in floorplan.py's NEAR, not placed:", left)
    board = pcbnew.LoadBoard(PCB)
    segs, vias = {"F": [], "B": []}, []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            vias.append((pcbnew.ToMM(p.x) - F.X0, pcbnew.ToMM(p.y) - F.Y0, pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2, t.GetNetname()))
            continue
        a, e = t.GetStart(), t.GetEnd()
        if t.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu):
            segs["F" if t.GetLayer() == pcbnew.F_Cu else "B"].append(
                (pcbnew.ToMM(a.x) - F.X0, pcbnew.ToMM(a.y) - F.Y0, pcbnew.ToMM(e.x) - F.X0, pcbnew.ToMM(e.y) - F.Y0,
                 pcbnew.ToMM(t.GetWidth()) / 2, t.GetNetname()))
    allseg = []      # every layer, for the nets kept apart
    for t in board.GetTracks():
        if t.GetClass() != "PCB_VIA":
            a, e = t.GetStart(), t.GetEnd()
            allseg.append((pcbnew.ToMM(a.x) - F.X0, pcbnew.ToMM(a.y) - F.Y0, pcbnew.ToMM(e.x) - F.X0, pcbnew.ToMM(e.y) - F.Y0,
                           pcbnew.ToMM(t.GetWidth()) / 2, t.GetNetname()))

    def apart(net):   # the nets this one keeps rr.APART_MM from
        return {n for a, b in rr.APART for x, y in ((a, b), (b, a)) if net in x for n in y}
    print(f"copper on the board: {len(segs['F'])} top and {len(segs['B'])} underside segments, {len(vias)} vias")

    def crosses(s, b):   # segment s through box b (Liang-Barsky)
        t0, t1 = 0.0, 1.0
        dx, dy = s[2] - s[0], s[3] - s[1]
        for p_, q_ in ((-dx, s[0] - b[0]), (dx, b[1] - s[0]), (-dy, s[1] - b[2]), (dy, b[3] - s[1])):
            if abs(p_) < 1e-12:
                if q_ < 0:
                    return False
            else:
                r = q_ / p_
                if p_ < 0:
                    t0 = max(t0, r)
                else:
                    t1 = min(t1, r)
                if t0 > t1:
                    return False
        return True

    hd = [boxes({r: pl[r]})[r][0] for r in ("J501", "J503")]
    n = int(ADD_REACH / F.G)
    offs = [(i * F.G, j * F.G) for i in range(-n, n + 1) for j in range(-n, n + 1) if math.hypot(i, j) <= n]
    for ref in new:
        a = rules[ref]
        point = isinstance(a[0], float)
        if not point and a[0] not in pl:
            print(f"not placed: {ref}, its anchor {a[0]} is not placed"); continue
        if point:
            t = a; anet = None
        else:
            ad, au, arot, aside = pl[a[0]]; ap = F.geom(F.FPID[a[0]], arot, aside)[1][a[1]][0]
            t = (ad + ap[0], au + ap[1]); anet = F.PIN_NET[a[0]].get(a[1])
        pad = next(p for p, n_ in F.PIN_NET[ref].items() if point or n_ == anet)
        R = ADD_REACH + 6
        bx = {r: v for r, v in boxes(pl).items() if v[0][0] < t[0] + R + 30 and v[0][1] > t[0] - R - 30}
        sg = {sd: [s for s in segs[sd] if min(s[0], s[2]) < t[0] + R and max(s[0], s[2]) > t[0] - R] for sd in segs}
        vs = [v for v in vias if abs(v[0] - t[0]) < R]
        asg = [s for s in allseg if min(s[0], s[2]) < t[0] + R and max(s[0], s[2]) > t[0] - R]
        qpads = []       # pads of the placed parts near here, with their nets
        for r, (od_, ou_, orot, oside) in pl.items():
            if abs(od_ - t[0]) < R + 30:
                for num, plist in F.geom(F.FPID[r], orot, oside)[1].items():
                    qpads += [((od_ + pb[0], od_ + pb[1], ou_ + pb[2], ou_ + pb[3]), F.PIN_NET[r].get(num)) for (x, y, pb, th) in plist]
        best = None
        for side in ("F", "B"):
            for rot in (0, 90, 180, 270):
                cy, pads = F.geom(F.FPID[ref], rot, side)
                px, py = pads[pad][0][0], pads[pad][0][1]
                for od, ou in offs:
                    gap = math.hypot(od, ou)
                    if best and gap >= best[0]:
                        continue
                    d, u = round((t[0] + od) / F.G) * F.G - px, round((t[1] + ou) / F.G) * F.G - py
                    B = (d + cy[0], d + cy[1], u + cy[2], u + cy[3])
                    if B[0] < F.EDGE or B[1] > F.L - F.EDGE or B[2] < F.EDGE or B[3] > F.W - F.EDGE:
                        continue
                    if side == "B" and (B[0] < F.UNDER_FRONT or any(hit(B, r) for r in F.REG_COPPER)
                                        or any(hit(B, h, F.SHROUD_GAP) for h in hd)):
                        continue
                    if side == "F" and (hit(B, F.BEZEL) or any(hit(B, s) for bs in F.shrouds().values() for s in bs)):
                        continue
                    if any(hit(B, (hd_ - dia / 2 - 0.5, hd_ + dia / 2 + 0.5, hu - dia / 2 - 0.5, hu + dia / 2 + 0.5))
                           for hd_, hu, dia in F.HOLES.values()):
                        continue
                    if any((hit(B, ob) if os_ == side else any(hit(p, B, JOINT) for p in ot)) for ob, os_, ot in bx.values()):
                        continue
                    far = True
                    for num, plist in pads.items():
                        foes = apart(F.PIN_NET[ref].get(num))
                        if not foes:
                            continue
                        m = rr.APART_MM
                        for (x, y, pb, tht) in plist:
                            P = (d + pb[0] - m, d + pb[1] + m, u + pb[2] - m, u + pb[3] + m)
                            if any(v[3] in foes and P[0] < v[0] < P[1] and P[2] < v[1] < P[3] for v in vs) or \
                                    any(s[5] in foes and crosses(s, P) for s in asg) or \
                                    any(n_ in foes and hit(P, q) for q, n_ in qpads):
                                far = False
                    if not far:
                        continue
                    clear = True
                    for num, plist in pads.items():
                        net = F.PIN_NET[ref].get(num)
                        for (x, y, pb, tht) in plist:
                            P = (d + pb[0] - ADD_CLEAR, d + pb[1] + ADD_CLEAR, u + pb[2] - ADD_CLEAR, u + pb[3] + ADD_CLEAR)
                            if any(P[0] - v[2] < v[0] < P[1] + v[2] and P[2] - v[2] < v[1] < P[3] + v[2] for v in vs) or \
                                    any(s[5] != net and crosses(s, (P[0] - s[4], P[1] + s[4], P[2] - s[4], P[3] + s[4]))
                                        for s in sg[side]):
                                clear = False
                    if clear:
                        best = (gap, d, u, rot, side)
        if best is None:
            print(f"not placed: {ref}, no free spot within {ADD_REACH:.0f} mm of {a}"); continue
        gap, d, u, rot, side = best
        pl[ref] = (round(d, 3), round(u, 3), rot, side)
        where = "the point" if point else f"{a[0]}.{a[1]}"
        print(f"added: {ref} at d {d:.2f} u {u:.2f} rot {rot} {'top' if side == 'F' else 'underside'}, pad {pad} {gap:.2f} mm from {where}")
    write(pl)
    return pl


def pt(d, u):
    return pcbnew.VECTOR2I(pcbnew.FromMM(F.X0 + d), pcbnew.FromMM(F.Y0 + u))


def hole(board, name, d, u, dia):
    """A non-plated hole as a board-only footprint."""
    fp = pcbnew.FOOTPRINT(board); fp.SetReference(name); fp.SetValue(f"hole {dia} mm")
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    fp.Reference().SetLayer(pcbnew.F_Fab); fp.Value().SetLayer(pcbnew.F_Fab)
    fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    pad = pcbnew.PAD(fp); size = pcbnew.VECTOR2I(pcbnew.FromMM(dia), pcbnew.FromMM(dia))
    pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); pad.SetLayerSet(pcbnew.PAD.UnplatedHoleMask())
    pad.SetShape(pcbnew.F_Cu, pcbnew.PAD_SHAPE_CIRCLE); pad.SetSize(pcbnew.F_Cu, size); pad.SetDrillSize(size)
    fp.Add(pad); fp.SetPosition(pt(d, u))
    return fp


def apply(pl):
    """Everything new is built before the first Remove: after a Remove KiCad's SWIG layer returns untyped objects."""
    mm = pcbnew.FromMM
    board = pcbnew.LoadBoard(PCB)
    comps = {c.get("ref"): c for c in F.ROOT.iter("comp")}
    old_fp = [f for f in board.Footprints()]
    old_edge = [d for d in board.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    board.SetCopperLayerCount(6)   # decision 238; pf_export.py sets each layer's role from pcbroute_rules.py
    tb = board.GetTitleBlock(); tb.SetTitle("SYNTSAMIX channel card"); tb.SetComment(0, "placement: scripts/placement.py")

    def net(name):
        if name.startswith("Net-("):   # the board escapes a slash inside a pin name, the netlist does not
            name = "Net-(" + name[5:-1].replace("/", "{slash}") + ")"
        n = board.FindNet(name)
        if n is None:
            n = pcbnew.NETINFO_ITEM(board, name); board.Add(n)
        return n

    add = []
    for ref in sorted(pl, key=key):
        d, u, rot, side = pl[ref]; c = comps[ref]
        lib, name = F.FPID[ref].split(":")
        fp = F.load(F.FPID[ref]); fp.SetFPID(pcbnew.LIB_ID(lib, name))
        board.Add(fp)                       # Flip needs the footprint on a board
        fp.SetReference(ref); fp.SetValue(c.findtext("value"))
        for f in c.iter("field"):           # the schematic's part fields (ProjectPN, MPN, supplier ...), hidden
            k = f.get("name")
            if k in ("Reference", "Value", "Footprint", "Datasheet", "Description"):
                continue
            fp.SetField(k, f.text or "")
            fld = fp.GetField(k)
            if fld is not None:
                fld.SetVisible(False)
        props = {p.get("name"): p.get("value") for p in c.iter("property")}
        fp.SetSheetname(props.get("Sheetname", "")); fp.SetSheetfile(props.get("Sheetfile", ""))
        fp.SetPath(pcbnew.KIID_PATH(c.find("sheetpath").get("tstamps") + c.findtext("tstamps").strip()))
        for flag, attr in (("dnp", pcbnew.FP_DNP), ("exclude_from_bom", pcbnew.FP_EXCLUDE_FROM_BOM)):
            fp.SetAttributes(fp.GetAttributes() | attr if flag in props else fp.GetAttributes() & ~attr)
        for p in fp.Pads():
            n = F.PIN_NET[ref].get(p.GetNumber())
            if n:
                p.SetNet(net(n))
            if ref in HEADER_DRILL and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                p.SetDrillSize(pcbnew.VECTOR2I(mm(HEADER_DRILL[ref]), mm(HEADER_DRILL[ref])))
        F.orient(fp, pt(d, u), rot, side)
        # references on the silkscreen only for the parts set or soldered by hand; the rest keep theirs hidden
        # until the silkscreen is drawn (dense SMD parts, text over pads)
        fp.Reference().SetVisible(bool(fp.GetAttributes() & pcbnew.FP_THROUGH_HOLE) or ref.startswith(("JP", "TP")))
        add.append(fp)
    for h, (d, u, dia) in F.HOLES.items():
        fp = hole(board, h, d, u, dia); board.Add(fp); add.append(fp)
    for a, b in (((0, 0), (F.L, 0)), ((F.L, 0), (F.L, F.W)), ((F.L, F.W), (0, F.W)), ((0, F.W), (0, 0))):
        seg = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(pt(*a)); seg.SetEnd(pt(*b)); seg.SetLayer(pcbnew.Edge_Cuts); seg.SetWidth(mm(0.05))
        board.Add(seg)
    for item in old_edge + old_fp:
        board.Remove(item)
    pcbnew.SaveBoard(PCB, board)
    s = open(PCB).read()   # the 318 mm card does not fit an A4 sheet (pcbnew's page settings are not scriptable)
    open(PCB, "w").write(s.replace('(paper "A4")', '(paper "A3")', 1))
    print(f"board written: {len(add)} footprints, outline {F.L:.0f} x {F.W:.0f} mm, 6 copper layers")


def pull():
    board = pcbnew.LoadBoard(PCB); pl = {}
    for fp in board.Footprints():
        ref = fp.GetReference()
        if ref not in F.FPID:
            continue
        p = fp.GetPosition()
        pl[ref] = (pcbnew.ToMM(p.x) - F.X0, pcbnew.ToMM(p.y) - F.Y0, int(round(fp.GetOrientationDegrees())) % 360,
                   "B" if fp.IsFlipped() else "F")
    old = read() if os.path.exists(CSV) else {}
    moved = sorted((r for r in pl if r in old and (abs(pl[r][0] - old[r][0]) > 0.001 or abs(pl[r][1] - old[r][1]) > 0.001
                                                     or pl[r][2] != old[r][2] or pl[r][3] != old[r][3])), key=key)
    write(pl)
    print(f"placement.csv read back from the board: {len(pl)} parts, {len(moved)} moved: {' '.join(moved)}")
    return pl


if __name__ == "__main__":
    if "--seed" in sys.argv:
        seed()
    pl = pull() if "--pull" in sys.argv else read()
    if "--add" in sys.argv:
        pl = add(pl)
    bad = check(pl)
    if "--apply" in sys.argv:
        if bad:
            sys.exit("not applied: fix the problems first")
        apply(pl)
