# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card layout report: figures from the routed copper that KiCad's DRC does not give. KiCad's Python:
  layout_report.py [board, default ../channel-card.kicad_pcb]
Track length by layer, plane pieces, vias on SMD pads, the comb's spine width, supply track resistance, regulator
copper, the ground path of the ESD parts, the longest close parallel runs, the nets kept apart and the tracks that
lie in a plane layer with what runs over them on the next layers. Resistances: DC at 20 degC, 1 oz outer
(35 um) and 0.5 oz inner (17.5 um) copper, along the best single path (parallel paths ignored, so on the high side)."""
import collections, heapq, math, os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbroute_rules as rr

MM = pcbnew.ToMM
RHO = 1.72e-5   # ohm mm
VIA_OHM = RHO * 1.6 / (math.pi * 0.3 * 0.018)   # 0.3 mm hole, 18 um plating (assumed minimum)
PAR_GAP, PAR_MIN = 0.35, 8.0    # parallel runs: edge to edge gap at most, total length at least (mm)
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'channel-card.kicad_pcb'))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
D = lambda p: (round(MM(p.x) - rr.X0, 3), round(MM(p.y) - rr.Y0, 3))
PT = lambda d, u: pcbnew.VECTOR2I(pcbnew.FromMM(rr.X0 + d), pcbnew.FromMM(rr.Y0 + u))
pads = [p for f in b.GetFootprints() for p in f.Pads()]
name = lambda p: p.GetParentFootprint().GetReference() + '.' + p.GetNumber()
tracks = [t for t in b.GetTracks() if t.GetClass() != 'PCB_VIA']
vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
zones = list(b.Zones())

print('## Tracks')
ln = collections.Counter()
for t in tracks:
    ln[b.GetLayerName(t.GetLayer())] += MM(t.GetLength())
print('  ' + ', '.join('%s %.2f m' % (k, v / 1000) for k, v in sorted(ln.items())), '; vias', len(vias))

print('## Planes and pours')
for z in zones:
    if z.GetIsRuleArea():
        continue
    l = z.GetLayerSet().Seq()[0]
    f = z.GetFilledPolysList(l)
    print('  %-16s %-8s %4d mm2 of %4d, pieces %d' % (z.GetZoneName(), b.GetLayerName(l), f.Area() / 1e12, z.Outline().Area() / 1e12, f.OutlineCount()))

print('## Vias on SMD pads (solder runs into an open hole: only with filled and capped vias)')
n = 0
for v in vias:
    p0, r = v.GetPosition(), v.GetDrillValue() // 2
    for p in pads:
        if p.HasHole() or abs(p.GetPosition().x - p0.x) > 8e6 or abs(p.GetPosition().y - p0.y) > 8e6:
            continue
        if any(p.IsOnLayer(l) and p.GetEffectiveShape(l).Collide(p0, r) for l in (pcbnew.F_Cu, pcbnew.B_Cu)):
            n += 1
            if n <= 8:
                print('  ', name(p), p.GetNetname(), D(p0))
print('  total', n)

print('## Comb spines: least copper width across the 2 mm spine')
for net, d0, d1, u0, u1 in rr.guards():
    z = next(z for z in zones if z.GetZoneName() == net + '-comb')
    f = z.GetFilledPolysList(z.GetLayerSet().Seq()[0])
    worst = (9, 0)
    for i in range(int((d1 - d0 - 2) / 0.25)):
        d = d0 + 1 + i * 0.25
        w = sum(f.Contains(PT(d, u0 + 0.05 + 0.1 * j)) for j in range(int((u1 - u0) / 0.1))) * 0.1
        worst = min(worst, (round(w, 2), round(d, 2)))
    print('  %s: %.1f mm at d %.1f' % (net, *worst))

print('## Supply tracks: resistance from the source pad to the farthest pad')


def paths(net, src, pieces=False):
    """Dijkstra over the net's tracks, vias, pads and pours; an item is a hub node, tracks are split where others meet them"""
    ts = [t for t in tracks if t.GetNetname() == net]; vs = [v for v in vias if v.GetNetname() == net]
    ps = [p for p in pads if p.GetNetname() == net]
    g = collections.defaultdict(list)

    def link(a, c, r):
        g[a].append((c, r)); g[c].append((a, r))
    pts = {}
    for t in ts:
        for e in (t.GetStart(), t.GetEnd()):
            pts.setdefault((t.GetLayer(), e.x, e.y), pcbnew.VECTOR2I(e.x, e.y))
    for v in vs:
        q = v.GetPosition()
        hub = ('via', q.x, q.y)
        for l in {t.GetLayer() for t in ts} | {pcbnew.F_Cu, pcbnew.B_Cu}:
            pts.setdefault((l, q.x, q.y), pcbnew.VECTOR2I(q.x, q.y)); link(hub, (l, q.x, q.y), VIA_OHM / 2)
            for k, e in list(pts.items()):
                if k[0] == l and math.hypot(e.x - q.x, e.y - q.y) < v.GetWidth(pcbnew.F_Cu) / 2:
                    link((l, q.x, q.y), k, 0)
    for t in ts:
        a, l, w = t.GetStart(), t.GetLayer(), MM(t.GetWidth())
        th = 0.035 if l in (pcbnew.F_Cu, pcbnew.B_Cu) else 0.0175
        on = sorted((math.hypot(e.x - a.x, e.y - a.y), k) for k, e in pts.items() if k[0] == l and t.HitTest(e))
        for (x0, k0), (x1, k1) in zip(on, on[1:]):
            link(k0, k1, RHO * (x1 - x0) / 1e6 / (w * th))
    for p in ps:
        for k, e in pts.items():
            if p.IsOnLayer(k[0]) and p.HitTest(e):
                link(name(p), k, 0)
    for z in zones:   # every piece of a pour or plane is a node without resistance of its own
        if z.GetNetname() != net:
            continue
        l = z.GetLayerSet().Seq()[0]; full = z.GetFilledPolysList(l)
        for i in range(full.OutlineCount()):
            f = pcbnew.SHAPE_POLY_SET(); f.AddOutline(full.COutline(i))
            for h in range(full.HoleCount(i)):
                f.AddHole(full.CHole(i, h))
            node = 'piece %s %d (%d mm2)' % (z.GetZoneName(), i, f.Area() / 1e12)
            for v in vs:
                if f.Collide(v.GetPosition(), int(0.35e6)):
                    q = v.GetPosition(); link(node, ('via', q.x, q.y), 0)
            for k, e in pts.items():   # a track that ends in the pour
                if k[0] == l and f.Collide(e, 0):
                    link(node, k, 0)
            for p in ps:
                if (p.IsOnLayer(l) or p.HasHole()) and f.Collide(p.GetPosition(), int(1.3e6)):
                    link(node, name(p), 0)
    dist, order, h = {}, 0, [(0.0, i, s) for i, s in enumerate(src)]
    while h:
        r, _, x = heapq.heappop(h)
        if x in dist:
            continue
        dist[x] = r
        for y, w in g[x]:
            if y not in dist:
                order += 1; heapq.heappush(h, (r + w, 1000 + order, y))
    if pieces:
        return sorted((dist.get(n, 9999), n) for n in g if isinstance(n, str) and n.startswith('piece'))
    return sorted(((dist.get(name(p), 9999), name(p)) for p in ps), reverse=True)


for net, ref in (('PGND', 'J503'), ('/Chain and power/+20V_RAW', 'J503'), ('/Chain and power/-20V_RAW', 'J503'), ('+5V', 'U503'), ('+5V_SW', 'R508'), ('VEE', None)):
    src = [name(p) for p in pads if p.GetNetname() == net and p.GetParentFootprint().GetReference() == ref]
    if not src:   # VEE: made by a zener, its source is the node with the zener's pad
        src = [name(p) for p in pads if p.GetNetname() == net and p.GetParentFootprint().GetReference().startswith('D')][:1]
    if src:
        r = paths(net, src)
        print('  %-28s from %s: %s' % (net, src[0], ', '.join('%s %.2f ohm' % (n, x) for x, n in r[:4])))

print('## Pieces of the supply rails and the tracks and vias that link them (from the regulator; copper of the pieces not counted)')
for net, src in (('+15V', 'U501.2'), ('-15V', 'U502.3')):
    print('  %s: %s' % (net, ', '.join('%s %.3f ohm' % (n, r) for r, n in paths(net, [src], True))))

print('## ESD parts: ground pad to its nearest AGND via')
for ref in ('D6', 'D7', 'D8', 'D9', 'D187'):
    f = b.FindFootprintByReference(ref)
    for p in f.Pads():
        if p.GetNetname() == rr.AGND:
            print('  %s.%s %.1f mm' % (ref, p.GetNumber(), min(MM(int(math.hypot(v.GetPosition().x - p.GetPosition().x, v.GetPosition().y - p.GetPosition().y))) for v in vias if v.GetNetname() == rr.AGND)))

print('## Parallel runs closer than %.2f mm, by net pair (at least %.0f mm in total)' % (PAR_GAP, PAR_MIN))
SUP = {rr.AGND, 'PGND', '+5V', '+5V_SW', 'VEE', *rr.RAILS, *rr.WIDTH}
seg = collections.defaultdict(list)
for t in tracks:
    if t.GetNetname() not in SUP:
        a, e = D(t.GetStart()), D(t.GetEnd())
        L = math.dist(a, e)
        if L > 0.5:
            ang = round(math.degrees(math.atan2(e[1] - a[1], e[0] - a[0])) % 180) % 180
            seg[(t.GetLayer(), ang)].append((a, e, L, MM(t.GetWidth()), t.GetNetname()))
par = collections.Counter()
for (l, ang), s in seg.items():
    c, q = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    s = sorted((-a[0] * q + a[1] * c, *sorted((a[0] * c + a[1] * q, e[0] * c + e[1] * q)), w, n) for a, e, L, w, n in s)
    for i, x in enumerate(s):
        for y in s[i + 1:]:
            if y[0] - x[0] > 1.5:
                break
            if x[4] != y[4] and y[0] - x[0] - (x[3] + y[3]) / 2 <= PAR_GAP:
                o = min(x[2], y[2]) - max(x[1], y[1])
                if o > 0:
                    par[tuple(sorted((x[4], y[4])))] += o
for (m, n), v in par.most_common(40):
    if v >= PAR_MIN:
        print('  %5.1f mm  %s | %s' % (v, m, n))

print('## Nets kept apart (pcbroute_rules.py APART, %.1f mm): the nearest copper on one layer, edge to edge' % rr.APART_MM)


def seg_dist(a, e, c, f):
    """Least distance between the segments a-e and c-f (points for a via or a pad corner)."""
    def pd(p, q, r):
        vx, vy = r[0] - q[0], r[1] - q[1]; n = vx * vx + vy * vy
        t = 0 if n == 0 else max(0, min(1, ((p[0] - q[0]) * vx + (p[1] - q[1]) * vy) / n))
        return math.hypot(p[0] - q[0] - t * vx, p[1] - q[1] - t * vy)
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if a != e and c != f and o(a, e, c) * o(a, e, f) < 0 and o(c, f, a) * o(c, f, e) < 0:
        return 0.0
    return min(pd(a, c, f), pd(e, c, f), pd(c, a, e), pd(f, a, e))


def shapes(nets):
    """-> [(layer id, [segments], half width, text)] of the nets' tracks, vias and pads."""
    out = []
    for t in tracks:
        if t.GetNetname() in nets:
            out.append((t.GetLayer(), [(D(t.GetStart()), D(t.GetEnd()))], MM(t.GetWidth()) / 2, '%s track %s' % (t.GetNetname(), b.GetLayerName(t.GetLayer()))))
    for v in vias:
        if v.GetNetname() in nets:
            out.append((None, [(D(v.GetPosition()), D(v.GetPosition()))], MM(v.GetWidth(pcbnew.F_Cu)) / 2, '%s via' % v.GetNetname()))
    for p in pads:
        if p.GetNetname() in nets:
            bb = p.GetBoundingBox(); c = [D(pcbnew.VECTOR2I(x, y)) for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom()))]
            lay = None if p.HasHole() else (pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)
            out.append((lay, list(zip(c, c[1:] + c[:1])), 0.0, '%s pad %s' % (p.GetNetname(), name(p))))
    return out


for A, B in rr.APART:
    sa, sb = shapes(set(A)), shapes(set(B))
    found = []
    for la, ga, wa, ta in sa:
        for lb, gb, wb, tb in sb:
            if la is not None and lb is not None and la != lb:
                continue
            if abs(ga[0][0][0] - gb[0][0][0]) > 40:
                continue
            dist = min(seg_dist(p, q, r, s) for p, q in ga for r, s in gb) - wa - wb
            if dist < 3 * rr.APART_MM:
                found.append((round(dist, 2), ta, tb, ga[0][0]))
    seen, n = set(), 0
    for dist, ta, tb, at in sorted(found):
        if (ta, tb) in seen:
            continue
        seen.add((ta, tb)); n += 1
        if n <= 12:
            print('  %5.2f mm  %s | %s  at d %.1f u %.1f%s' % (dist, ta, tb, at[0], at[1], '' if dist >= rr.APART_MM else '  (closer than the rule)'))
    if not found:
        print('  nothing within %.1f mm' % (3 * rr.APART_MM))

print('## Tracks in a plane layer (a lane of pf_one.py --lane) and the tracks and pads of the next layers within %.1f mm of them' % 0.3)
STACK = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
SIGNAL = (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)
lane = collections.defaultdict(list)
for t in tracks:
    if t.GetLayer() not in SIGNAL and t.GetNetname() not in SUP:
        lane[(t.GetNetname(), t.GetLayer())].append((D(t.GetStart()), D(t.GetEnd()), MM(t.GetWidth()) / 2))
for (net, l), segs in sorted(lane.items()):
    print('  %s on %s: %.1f mm, d %.1f to %.1f' % (net, b.GetLayerName(l), sum(math.dist(a, e) for a, e, w in segs),
                                                  min(min(a[0], e[0]) for a, e, w in segs), max(max(a[0], e[0]) for a, e, w in segs)))
    near = [STACK[i] for i in (STACK.index(l) - 1, STACK.index(l) + 1)]
    over = collections.Counter()
    for kind, la, g, w, text in [('t', *x) for x in shapes({t.GetNetname() for t in tracks} - {net})]:
        if la not in near or text.split(' ')[1] != 'track':
            continue
        (p, q), = g
        n = max(1, int(math.dist(p, q) / 0.25))
        for i in range(n):
            x = (p[0] + (q[0] - p[0]) * (i + .5) / n, p[1] + (q[1] - p[1]) * (i + .5) / n)
            if any(abs(a[0] - x[0]) < 12 and seg_dist(x, x, a, e) - w - hw <= 0.3 for a, e, hw in segs if min(a[0], e[0]) - 1 < x[0] < max(a[0], e[0]) + 1):
                over[text] += math.dist(p, q) / n
    for p in pads:
        if p.GetNetname() != net and any(p.IsOnLayer(x) for x in near):
            c = D(p.GetPosition()); r = MM(max(p.GetSize(near[0]).x, p.GetSize(near[0]).y)) / 2 if hasattr(p, 'GetSize') else 0.5
            if any(seg_dist(c, c, a, e) - hw <= 0.3 + r * 0 and abs(a[0] - c[0]) < 12 for a, e, hw in segs):
                over['%s pad %s (centre over the lane)' % (p.GetNetname(), name(p))] += 0
    for text, v in sorted(over.items(), key=lambda kv: -kv[1])[:25]:
        print('    %5.1f mm  %s' % (v, text) if v else '           %s' % text)
if not lane:
    print('  none')
