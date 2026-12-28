# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card routing, step 1: the base board and its geometry for the router. KiCad's Python, KiCad closed:
  pf_export.py <board> <work dir> [--keep [--rip=net,net | --rip=from:<d>] [--noapart]] [--nofixed]
1 removes every track, via and zone from a copy of the board (the copper is rebuilt from the scripts each time);
  with --keep the board is a routed one from pcbroute_build.py and all its copper stays, locked: the repair pass,
  in which pf_route.py only ties again the pads whose via the filled plane left on an island; the same export
  serves new parts on a routed board (pf_one.py, fr_route.py --add) and then also holds keep-out areas for the
  nets of pcbroute_rules.py's APART (not with --noapart: the keep-outs close their ground to every net, so they
  serve only while the APART nets themselves are routed); --rip takes the named nets' tracks and vias off again
  (the nets that pf_one.py --breach found in a new net's way), --rip=from:<d> those of every plain signal net with
  a pad at d or behind it (not the supply, plane, critical and APART nets), to be routed anew,
2 adds the zones of pcbroute_rules.py (the AGND planes, the +15V/-15V comb and -20V_RAW island, the regulator tab
  copper underneath) and its fixed tracks and vias, locked,
3 writes <work>/base.kicad_pcb (zones unfilled) and <work>/geo.json: every pad, fixed track and via as polygons at
  the inflations the router needs, the holes, the zone outlines, and the nets to route with their clusters.
Coordinates in geo.json: d, u (mm from the card's front and left edge), as pcbroute_rules.py.
Method and file format from the author's ESP32-PDM project (hardware/pdm-4ch/scripts/pf_export.py)."""
import json, os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbroute_rules as rr

M, MM = pcbnew.FromMM, pcbnew.ToMM
LID = {'F.Cu': pcbnew.F_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu, 'In3.Cu': pcbnew.In3_Cu,
       'In4.Cu': pcbnew.In4_Cu, 'B.Cu': pcbnew.B_Cu}
LAY = {n: LID[n] for n in rr.SIGNAL}      # the layers tracks run on
MARGIN = 0.045         # raster margin: at 0.04 a track came 0.003 mm short to a QSOP pad corner, at 0.05 the board did not close
HALF = rr.TRACK / 2
VIA_R = rr.VIA / 2
ESCAPE = 0.6           # round a routed pad the outline of a foreign pour gives way (the fill retreats there)
HOLE = 0.25            # copper to a hole (project rule)


def P(d, u):
    return pcbnew.VECTOR2I(M(rr.X0 + d), M(rr.Y0 + u))


def polys(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.COutline(i)
        out.append([(round(MM(o.CPoint(j).x) - rr.X0, 4), round(MM(o.CPoint(j).y) - rr.Y0, 4)) for j in range(o.PointCount())])
    return out


def zone(b, name, net, layer, pts, prio=0):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(b.FindNet(net)); z.SetZoneName(name); z.SetAssignedPriority(prio)
    o = z.Outline(); o.NewOutline()
    for d, u in pts:
        o.Append(M(rr.X0 + d), M(rr.Y0 + u))
    z.SetMinThickness(M(0.2)); z.SetLocalClearance(M(rr.ZONE_CLEARANCE))
    # thermal relief: a 0.25 mm gap, so the web between two header pins 2.54 mm apart survives (at KiCad's 0.5 mm an
    # AGND pin in the middle of J1 was left on an island of its own)
    z.SetThermalReliefGap(M(rr.THERMAL_GAP)); z.SetThermalReliefSpokeWidth(M(rr.THERMAL_SPOKE))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
    return z


def rect(d0, d1, u0, u1):
    return [(d0, u0), (d1, u0), (d1, u1), (d0, u1)]


def set_layers(b):
    b.SetCopperLayerCount(6)
    ls = b.GetEnabledLayers()
    for n in LID:
        ls.AddLayer(LID[n])
    b.SetEnabledLayers(ls)
    for n, l in LID.items():
        b.SetLayerType(l, pcbnew.LT_SIGNAL if n in rr.SIGNAL else pcbnew.LT_POWER)


def add_zones(b):
    e = rr.EDGE
    assert b.FindNet(rr.AGND), 'no AGND net on the board'
    for ln in rr.AGND_LAYERS:
        zone(b, 'AGND-' + ln, rr.AGND, LID[ln], rect(e, rr.L - e, e, rr.W - e))
    comb = LID[rr.COMB_LAYER]
    for net, pts in rr.comb().items():
        zone(b, net + '-comb', net, comb, pts)
    n, d0, d1, u0, u1 = rr.RAW_ISLAND
    zone(b, 'RAW-comb', n, comb, rect(d0, d1, u0, u1), prio=1)
    for n, d0, d1, u0, u1 in rr.REG_COPPER:
        z = zone(b, 'TAB ' + n.split('/')[-1], n, pcbnew.B_Cu, rect(d0, d1, u0, u1))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)   # the tab sits solid in its copper (heat)


def add_fixed(b):
    for r in rr.TRACKS:
        pts = [P(*p) for p in r['pts']]
        for a, e in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(e); t.SetWidth(M(r['width']))
            t.SetLayer(b.GetLayerID(r['layer'])); t.SetNet(b.FindNet(r['net'])); t.SetLocked(True); b.Add(t)
    for r in rr.VIAS:
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(*r['at'])); v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetWidth(pcbnew.F_Cu, M(rr.VIA)); v.SetDrill(M(rr.VIA_DRILL))
        v.SetNet(b.FindNet(r['net'])); v.SetLocked(True); b.Add(v)


def add_apart(b):
    """Keep-out areas for the router (rule areas, in the work copy only): on each signal layer the copper of the second
    group of every pair in pcbroute_rules.py's APART, grown by APART_MM, less APART_PAD round the first group's pads.
    Used with --keep, where the first group's nets are the ones still to route."""
    items = [p for fp in b.GetFootprints() for p in fp.Pads()] + list(b.GetTracks())
    for ln, lid in LAY.items():
        quiet, loud = pcbnew.SHAPE_POLY_SET(), pcbnew.SHAPE_POLY_SET()
        for A, B in rr.APART:
            for it in items:
                if not it.IsOnLayer(lid):
                    continue
                if it.GetNetname() in B:
                    it.TransformShapeToPolygon(quiet, lid, M(rr.APART_MM), M(0.01), pcbnew.ERROR_OUTSIDE)
                elif it.GetNetname() in A:
                    it.TransformShapeToPolygon(loud, lid, M(rr.APART_PAD), M(0.01), pcbnew.ERROR_OUTSIDE)
        quiet.Simplify(); loud.Simplify(); quiet.BooleanSubtract(loud); quiet.Fracture()
        if quiet.OutlineCount() == 0:
            continue
        for i in range(quiet.OutlineCount()):   # one rule area per outline: a zone keeps only one in the file
            z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayer(lid); z.SetZoneName('apart-%s-%d' % (ln, i))
            z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False)
            o = z.Outline(); o.NewOutline()
            c = quiet.COutline(i)
            for j in range(c.PointCount()):
                o.Append(c.CPoint(j).x, c.CPoint(j).y)
            b.Add(z)
        print('keep-out', ln, quiet.OutlineCount(), 'areas, %.0f mm2' % (quiet.Area() / 1e12))


def add_stitch(b, add=True):
    """Stitching vias of the regulator tab copper into the comb layer (heat, decision 110): a grid over each area, off every
    pad of both sides (no via on an SMD pad) and off the holes. -> [(x, y) internal units]"""
    pads = [p for fp in b.GetFootprints() for p in fp.Pads()]
    keep = M(rr.VIA / 2 + rr.CLEARANCE + 0.1)
    boxes = []
    for p in pads:   # more room round the pads of the top side: its parts above the tab copper need their tracks
        bb = p.GetBoundingBox()
        bb.Inflate(keep if p.IsOnLayer(pcbnew.B_Cu) and not p.IsOnLayer(pcbnew.F_Cu) else M(rr.STITCH_TOP_KEEP))
        boxes.append(bb)
    out = []
    for net, d0, d1, u0, u1 in rr.REG_COPPER:
        n = b.FindNet(net)
        nd, nu = int((d1 - d0 - 2 * rr.STITCH_INSET) / rr.STITCH), int((u1 - u0 - 2 * rr.STITCH_INSET) / rr.STITCH)
        for i in range(nd + 1):
            for j in range(nu + 1):
                d = d0 + rr.STITCH_INSET + (d1 - d0 - 2 * rr.STITCH_INSET) * i / nd
                u = u0 + rr.STITCH_INSET + (u1 - u0 - 2 * rr.STITCH_INSET) * j / nu
                pt = P(d, u)
                if net == rr.RAW_ISLAND[0] and not (rr.RAW_ISLAND[3] + 0.6 <= u <= rr.RAW_ISLAND[4] - 0.6):
                    continue   # outside the island (the -15V spine passes there)
                if any(bb.Contains(pt) for bb in boxes):
                    continue
                out.append((pt.x, pt.y))
                if add:
                    v = pcbnew.PCB_VIA(b); v.SetPosition(pt); v.SetViaType(pcbnew.VIATYPE_THROUGH)
                    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetWidth(pcbnew.F_Cu, M(rr.VIA)); v.SetDrill(M(rr.VIA_DRILL))
                    v.SetNet(n); v.SetLocked(True); b.Add(v)
    return out


def main():
    board, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    b = pcbnew.LoadBoard(board)
    bb = b.GetBoardEdgesBoundingBox()
    assert abs(MM(bb.GetX()) - rr.X0) < 0.1 and abs(MM(bb.GetWidth()) - rr.L) < 0.2 and abs(MM(bb.GetHeight()) - rr.W) < 0.2, 'outline'
    keep = '--keep' in sys.argv
    if '--nofixed' in sys.argv:   # the first pass, for the critical nets themselves
        rr.TRACKS, rr.VIAS = [], []
    if keep:
        stitch = set(add_stitch(b, add=False))
        if '--noapart' not in sys.argv:
            add_apart(b)
        rip = set(next((a[6:].split(',') for a in sys.argv if a.startswith('--rip=')), []))
        if len(rip) == 1 and list(rip)[0].startswith('from:'):
            d_from = float(list(rip)[0][5:])
            hold = set(rr.CRITICAL) | set(rr.WIDTH) | {n for A, B in rr.APART for n in A + B}
            rip = {p.GetNetname() for fp in b.GetFootprints() for p in fp.Pads()
                   if MM(p.GetPosition().x) - rr.X0 >= d_from and p.GetNetname() and not rr.tie_kind(p.GetNetname())
                   and p.GetNetname() not in hold}
            rip &= {t.GetNetname() for t in b.GetTracks()}
        gone = [t for t in b.GetTracks() if t.GetNetname() in rip]
        assert not rip or {t.GetNetname() for t in gone} == rip, 'a net to rip has no copper: check the names'
        for t in gone:
            b.Remove(t)
        if rip:
            print('ripped: %d tracks and vias of %d nets' % (len(gone), len(rip)))
    else:
        old = list(b.GetTracks()) + list(b.Zones())
        set_layers(b); add_zones(b); add_fixed(b)
        stitch = set(add_stitch(b))
        for t in old:
            b.Remove(t)
    base = os.path.join(out, 'base.kicad_pcb')
    pcbnew.SaveBoard(base, b)
    b = pcbnew.LoadBoard(base)

    routed = lambda net: bool(net)
    b.BuildConnectivity()
    conn = b.GetConnectivity()
    items = [p for fp in b.GetFootprints() for p in fp.Pads()] + list(b.GetTracks())
    uid = lambda x: x.m_Uuid.AsString()
    cid, k = {}, 0
    is_stitch = lambda x: x.GetClass() == 'PCB_VIA' and (x.GetPosition().x, x.GetPosition().y) in stitch
    for it in items:
        if it.GetNetCode() <= 0 or uid(it) in cid or is_stitch(it):
            continue
        k += 1
        stack = [it]
        while stack:
            x = stack.pop()
            if uid(x) in cid:
                continue
            cid[uid(x)] = k
            for y in conn.GetConnectedItems(x):
                if y.GetNetCode() == it.GetNetCode() and uid(y) not in cid and y.GetClass() != 'ZONE':
                    stack.append(y)

    def shape(it, lay, inf):
        ps = pcbnew.SHAPE_POLY_SET()
        it.TransformShapeToPolygon(ps, lay, M(inf), M(0.01), pcbnew.ERROR_OUTSIDE)
        return polys(ps)

    geo = {'items': [], 'zones': [], 'margin': MARGIN, 'size': [rr.L, rr.W]}
    c = rr.CLEARANCE
    for it in items:
        net = it.GetNetname()
        lays = [ln for ln, l in LAY.items() if it.IsOnLayer(l)]
        is_pad = it.GetClass() == 'PAD'
        e = {'net': net, 'layers': lays, 'cl': cid.get(uid(it), 0),
             'kind': 'pad' if is_pad else 'via' if it.GetClass() == 'PCB_VIA' else 'track',
             'ref': it.GetParentFootprint().GetReference() + '.' + it.GetNumber() if is_pad else '',
             'at': [round(MM(it.GetPosition().x) - rr.X0, 4), round(MM(it.GetPosition().y) - rr.Y0, 4)]}
        if is_pad:
            e['smd'] = not it.HasHole()
            e['tht'] = bool(it.HasHole() and it.GetAttribute() == pcbnew.PAD_ATTRIB_PTH)
        elif e['kind'] == 'via':
            e['tht'] = True
            e['stitch'] = is_stitch(it)
            ps = pcbnew.SHAPE_POLY_SET()   # the hole keeps every other via away, its own net's too
            it.TransformShapeToPolygon(ps, pcbnew.F_Cu, M(HOLE + VIA_R + MARGIN - (rr.VIA - rr.VIA_DRILL) / 2), M(0.01), pcbnew.ERROR_OUTSIDE)
            e['hole_v'] = polys(ps)
        for key, inf in (('tf', c + HALF + MARGIN), ('v', c + VIA_R + MARGIN), ('raw', 0), ('esc', ESCAPE),
                         ('vpad', VIA_R + MARGIN)):
            if key == 'esc' and not (is_pad and routed(net)):
                continue
            if key == 'vpad' and not (is_pad and not it.HasHole()):
                continue
            e[key] = {ln: shape(it, LAY[ln], inf) for ln in lays}
        if is_pad and it.HasHole():
            for key, inf in (('hole_t', HOLE + HALF + MARGIN), ('hole_v', HOLE + VIA_R + MARGIN)):
                ps = pcbnew.SHAPE_POLY_SET()
                it.TransformHoleToPolygon(ps, M(inf), M(0.01), pcbnew.ERROR_OUTSIDE)
                e[key] = polys(ps)
        if lays or 'hole_t' in e:
            geo['items'].append(e)
    # the planes as they really fill round the pads and holes (islands removed): a rail via must land in copper
    # that is part of the rail, and a finger cut off by a row of pins is not
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    for z in b.Zones():
        lays = [b.GetLayerName(l) for l in z.GetLayerSet().Seq()]
        kind = 'rule' if z.GetIsRuleArea() else 'plane' if lays[0].startswith('In') else 'pour'
        e = {'name': z.GetZoneName(), 'net': z.GetNetname(), 'layers': lays, 'kind': kind,
             'poly': polys(z.Outline()), 'zc': MM(z.GetLocalClearance() or M(c))}
        if kind == 'plane':
            ps = z.GetFilledPolysList(z.GetLayerSet().Seq()[0])
            e['fill'] = polys(ps)
            e['fill_holes'] = [[(round(MM(h.CPoint(j).x) - rr.X0, 4), round(MM(h.CPoint(j).y) - rr.Y0, 4)) for j in range(h.PointCount())]
                               for i in range(ps.OutlineCount()) for h in [ps.CHole(i, q) for q in range(ps.HoleCount(i))]]
        geo['zones'].append(e)
    nets = {e['net'] for e in geo['items'] if e['net']}
    geo['width'] = {n: (rr.TIE_WIDTH if rr.tie_kind(n) else rr.width(n)) for n in nets}
    geo['tie'] = {n: rr.tie_kind(n) for n in nets if rr.tie_kind(n)}
    geo['critical'] = list(rr.CRITICAL)
    geo['guards'] = [{'net': n, 'poly': [rect(d0, d1, u0, u1)]} for n, d0, d1, u0, u1 in rr.guards()]
    json.dump(geo, open(os.path.join(out, 'geo.json'), 'w'))
    print('stitching vias', len(stitch))
    print('items', len(geo['items']), 'zones', len(geo['zones']), 'nets', len(nets), 'clusters', k)


main()
