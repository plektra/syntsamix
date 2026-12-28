# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card routing: one net at a time through a routed board, for new parts whose long net Freerouting finds no
way for (the direct output's feeds L_PRE and R_PRE, decision 241). Python 3 with numpy and pillow:
  pf_one.py <work dir> <net> [<net> ...] [--via N] [--png] [--breach] [--lane=<plane layer>] [--pad=REF.PIN]
            [--into=<routes.json>]
Reads <work>/geo.json of pf_export.py --keep (all the board's copper, and the keep-out areas of pcbroute_rules.py's
APART), rasterizes the three signal layers at 0.05 mm and joins the net's separate pieces by the cheapest path
(A*): tracks at 0, 45 and 90 degrees, a via costs --via mm of track (default 3), no via on an SMD pad, in a comb
spine or within the hole rule of another hole. Every other net's copper is an obstacle at the board's clearance;
nothing is moved. The nets are routed in the order given, each seeing the ones before it. Writes (adds to)
<work>/one.json ({'tracks': [{net, layer, width, pts}], 'vias': [{net, at}]}), which fr_route.py --add puts on the
base. When a net finds no path it prints how far it came on each layer. Then --breach finds the cheapest way
through: the tracks and vias of the plain signal nets (not the supply, plane, critical or input nets; never a pad)
may be crossed at a price that grows with the size of the net crossed; it prints the nets in the way and writes
nothing. Take those nets off the kept board (pf_export.py --keep --rip=a,b), route the long net, and let
fr_route.py --add (or this script) route the ripped nets again.
--lane=In4.Cu opens that plane layer to the nets of this run as a fourth layer: the track lies in the plane, whose
fill gives way round it, clear of every via and through-hole pad. For the few long nets that find no way on the
signal layers; the plane must stay in one piece (layout_report.py).
--pad=REF.PIN joins only that pad's piece to the rest of its net (a supply tie that Freerouting left open: any
copper of a plane net is as good as its plane). --into adds the result to a routes.json as well.
The maps follow pf_route.py (same geo.json polygons and margins); the search is this script's own."""
import heapq, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbroute_rules as rr   # noqa: E402

G = 0.05
LAYERS = list(rr.SIGNAL)
HALF, VIA_R = rr.TRACK / 2, rr.VIA / 2
HOLE = 0.25


def inside(x, y, poly):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            c = not c
    return c


LANE_UNDER = 12   # price of a lane cell under signal copper of the next layer, in cells of plain length


def main():
    work = sys.argv[1]
    nets = [a for a in sys.argv[2:] if not a.startswith('--')]
    via_mm = float(sys.argv[sys.argv.index('--via') + 1]) if '--via' in sys.argv else 3.0
    nets = [a for a in nets if a != str(via_mm) and a != sys.argv[sys.argv.index('--via') + 1]] if '--via' in sys.argv else nets
    geo = json.load(open(os.path.join(work, 'geo.json')))
    m = geo['margin']
    W, H = int(round(geo['size'][0] / G)) + 1, int(round(geo['size'][1] / G)) + 1
    N = W * H
    px = lambda p: (p[0] / G, p[1] / G)

    def mask(polys, ring=0.0):
        im = Image.new('1', (W, H), 0); d = ImageDraw.Draw(im)
        for p in polys:
            if len(p) < 3:
                continue
            pts = [px(q) for q in p]
            d.polygon(pts, fill=1)
            if ring > 0:
                r = ring / G
                d.line(pts + [pts[0]], fill=1, width=int(math.ceil(2 * r)))
                for x, y in pts:
                    d.ellipse([x - r, y - r, x + r, y + r], fill=1)
        return np.asarray(im, dtype=bool)

    def edge(e):
        k = int(math.ceil(e / G)); a = np.zeros((H, W), bool)
        a[:k + 1] = True; a[-k - 1:] = True; a[:, :k + 1] = True; a[:, -k - 1:] = True
        return a

    one_path = os.path.join(work, 'one.json')
    one = json.load(open(one_path)) if os.path.exists(one_path) else {'tracks': [], 'vias': []}
    one['tracks'] = [t for t in one['tracks'] if t['net'] not in nets]
    one['vias'] = [v for v in one['vias'] if v['net'] not in nets]

    def disc(r):
        k = int(math.ceil(r / G))
        return [(dx, dy) for dx in range(-k, k + 1) for dy in range(-k, k + 1) if math.hypot(dx, dy) * G <= r]

    def stamp(a, cells, r):
        """cells [(x, y)] grown by r into the bool map a."""
        for dx, dy in disc(r):
            for x, y in cells:
                if 0 <= x + dx < W and 0 <= y + dy < H:
                    a[y + dy, x + dx] = True

    extra = []   # the nets routed in this run: (net, layer index or None for a via, cells)
    for t in one['tracks']:   # nets routed in an earlier run of this work folder
        for a, e in zip(t['pts'], t['pts'][1:]):
            n = int(max(abs(e[0] - a[0]), abs(e[1] - a[1])) / G) + 1
            extra.append((t['net'], (LAYERS + [t['layer']]).index(t['layer']), [(int(round((a[0] + (e[0] - a[0]) * i / n) / G)),
                                                                 int(round((a[1] + (e[1] - a[1]) * i / n) / G))) for i in range(n + 1)]))
    for v in one['vias']:
        extra.append((v['net'], None, [(int(round(v['at'][0] / G)), int(round(v['at'][1] / G)))]))

    breach = '--breach' in sys.argv
    lane = next((a[7:] for a in sys.argv if a.startswith('--lane=')), None)
    lay = LAYERS + ([lane] if lane else [])
    NL = len(lay)
    fixed = set(rr.CRITICAL) | set(rr.WIDTH) | {n for A, B in rr.APART for n in A + B}
    size = {}
    for it in geo['items']:
        size[it['net']] = size.get(it['net'], 0) + 1
    soft = lambda it: breach and it['kind'] != 'pad' and it['net'] and not rr.tie_kind(it['net']) \
        and it['net'] not in fixed and not it['net'].startswith(rr.NO_RIP)
    crossed_all = set()
    for net in nets:
        mine = [it for it in geo['items'] if it['net'] == net]
        assert mine, 'no such net: ' + net
        blk, sw = [], []
        for l in LAYERS:
            polys = [p for it in geo['items'] if it['net'] != net and l in it['layers'] and not soft(it) for p in it['tf'][l]]
            im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)   # the price of crossing a plain net's copper
            for it in sorted((it for it in geo['items'] if soft(it) and l in it['layers'] and it['net'] != net
                              and it['net'] not in crossed_all), key=lambda it: size[it['net']]):
                for p in it['tf'][l]:
                    if len(p) >= 3:
                        dr.polygon([px(q) for q in p], fill=min(250, 20 + 2 * size[it['net']]))
            sw.append(np.asarray(im, dtype=np.uint8))
            polys += [p for it in geo['items'] if it['net'] != net and 'hole_t' in it for p in it['hole_t']]
            b = mask(polys) | edge(rr.EDGE + HALF + m)
            for z in geo['zones']:
                if l in z['layers'] and z['kind'] == 'rule':
                    b |= mask(z['poly'], HALF + m)
                elif l in z['layers'] and z['kind'] == 'pour' and z['net'] != net:
                    b |= mask(z['poly'], z['zc'] + HALF + m)
            blk.append(b)
        if lane:   # the plane layer: every via and through-hole pad of another net, and the holes
            first = lambda it: it['tf'][it['layers'][0]]
            polys = [p for it in geo['items'] if it['net'] != net and it['layers'] and (it['kind'] == 'via' or it.get('tht')) for p in first(it)]
            polys += [p for it in geo['items'] if it['net'] != net and 'hole_t' in it for p in it['hole_t']]
            blk.append(mask(polys) | edge(rr.EDGE + HALF + m))
            # no plane between the lane and the signal layer beside it: running under a signal net's copper there
            # costs LANE_UNDER times the length, so the lane crosses such tracks and does not follow them
            order = ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']
            beside = min(LAYERS, key=lambda l: abs(order.index(l) - order.index(lane)))
            quiet = lambda n: not n or n == rr.AGND or rr.tie_kind(n)
            under = mask([p for it in geo['items'] if it['net'] != net and beside in it['layers'] and not quiet(it['net'])
                          for p in it['tf'][beside]])
            sw.append((under * LANE_UNDER).astype(np.uint8))
        vpoly = [p for it in geo['items'] if it['net'] != net for l in it['layers'] for p in it['v'][l]]
        vpoly += [p for it in geo['items'] if 'vpad' in it for l in it['layers'] for p in it['vpad'][l]]
        vpoly += [p for it in geo['items'] if 'hole_v' in it for p in it['hole_v']]
        vb = mask(vpoly) | edge(rr.EDGE + VIA_R + m)
        for z in geo['zones']:
            if z['kind'] in ('rule', 'pour') and z['net'] != net:
                vb |= mask(z['poly'], VIA_R + m + (z['zc'] if z['kind'] == 'pour' else 0))
        for gd in geo.get('guards', []):
            if gd['net'] != net:
                vb |= mask(gd['poly'], VIA_R + rr.ZONE_CLEARANCE)
        for n2, li, cells in extra:   # the nets routed before this one
            if n2 == net:
                continue
            if li is not None and li >= len(blk):
                continue
            if li is None:
                for b in blk:
                    stamp(b, cells, rr.CLEARANCE + VIA_R + HALF + m)
                stamp(vb, cells, HOLE + rr.VIA_DRILL + m + 0.15)
            else:
                stamp(blk[li], cells, rr.CLEARANCE + 2 * HALF + m)
                stamp(vb, cells, rr.CLEARANCE + HALF + VIA_R + m)
        # the net's own pieces, by cluster: cells of their copper on each layer
        own = {}
        for it in mine:
            for li, l in enumerate(LAYERS):
                if l in it['layers']:
                    a = mask(it['raw'][l])
                    yy, xx = np.nonzero(a)
                    if len(yy) == 0:
                        yy, xx = np.array([int(round(it['at'][1] / G))]), np.array([int(round(it['at'][0] / G))])
                    own.setdefault(it['cl'], []).append(li * N + yy * W + xx)
                    if lane and li == 0 and (it['kind'] == 'via' or it.get('tht')):   # a via or pin is on the plane layer too
                        own[it['cl']].append(3 * N + yy * W + xx)
        own = {c: np.concatenate(v) for c, v in own.items()}
        big = max(own, key=lambda c: len(own[c]))
        target = np.zeros(NL * N, bool); target[own[big]] = True
        only = next((a[6:] for a in sys.argv if a.startswith('--pad=')), None)
        if only:   # this pad's piece against all the others
            src = next(it['cl'] for it in mine if it.get('ref') == only)
            for c in own:
                if c != src:
                    target[own[c]] = True
            big = None
        flat = np.concatenate([b.ravel() for b in blk])
        flat[target] = False                      # the net's own copper is open ground
        for c in own:
            flat[own[c]] = False
        blocked = flat.tobytes(); vblocked = vb.ravel().tobytes(); tgt = target.tobytes()
        price = np.concatenate([a.ravel() for a in sw]).tobytes()
        ty, tx = np.nonzero(target.reshape(NL, H, W).any(axis=0))
        box = (tx.min(), tx.max(), ty.min(), ty.max())
        via_cost = via_mm / G
        S2 = math.sqrt(2)
        moves = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, S2), (1, -1, S2), (-1, 1, S2), (-1, -1, S2)]

        def h(x, y):
            dx = max(box[0] - x, 0, x - box[1]); dy = max(box[2] - y, 0, y - box[3])
            return max(dx, dy) + (S2 - 1) * min(dx, dy)

        for c in sorted(own, key=lambda c: -len(own[c])):
            if c == big or (only and c != src):
                continue
            dist, prev, heap = {}, {}, []
            for s in own[c].tolist():
                dist[s] = 0.0
                heapq.heappush(heap, (h(s % N % W, s % N // W), 0.0, s))
            end = None
            lo = [10 ** 9] * NL; hi = [-1] * NL
            while heap:
                f, g, s = heapq.heappop(heap)
                if g > dist.get(s, 1e18):
                    continue
                if tgt[s]:
                    end = s; break
                li, r = divmod(s, N); y, x = divmod(r, W)
                if x < lo[li]:
                    lo[li] = x
                if x > hi[li]:
                    hi[li] = x
                for dx, dy, w in moves:
                    X, Y = x + dx, y + dy
                    if not (0 <= X < W and 0 <= Y < H):
                        continue
                    t = li * N + Y * W + X
                    if blocked[t]:
                        continue
                    ng = g + w + price[t]
                    if ng < dist.get(t, 1e18):
                        dist[t] = ng; prev[t] = s
                        heapq.heappush(heap, (ng + h(X, Y), ng, t))
                if not vblocked[r]:
                    for lj in range(NL):
                        if lj != li:
                            t = lj * N + r
                            if not blocked[t]:
                                ng = g + via_cost + price[t]
                                if ng < dist.get(t, 1e18):
                                    dist[t] = ng; prev[t] = s
                                    heapq.heappush(heap, (ng + h(x, y), ng, t))
            if end is None and '--png' in sys.argv:   # the ground covered (green) on the obstacles, per layer
                for li, l in enumerate(LAYERS):
                    a = np.zeros(N, bool)
                    a[[s % N for s in dist if s // N == li]] = True
                    rgb = np.where(blk[li][..., None], np.uint8([150, 150, 150]), np.uint8([255, 255, 255]))
                    rgb = np.where(a.reshape(H, W)[..., None], np.uint8([120, 220, 120]), rgb)
                    rgb = np.where((vb & ~blk[li])[..., None] & ~a.reshape(H, W)[..., None], np.uint8([255, 235, 200]), rgb)
                    Image.fromarray(rgb.astype(np.uint8)).save(os.path.join(work, 'reach-%s-%s.png' % (net.strip('/'), l)))
            if end is None:
                print('%s: no path from piece %d; reached d %s' % (net, c, ', '.join(
                    '%s %.1f..%.1f' % (lay[i], lo[i] * G, hi[i] * G) for i in range(NL) if hi[i] >= 0)), flush=True)
                continue
            path = [end]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            path.reverse()
            if breach:   # the nets whose copper the path crosses, and where
                hits = {}
                for s in path:
                    if price[s]:
                        li, r = divmod(s, N); x, y = r % W * G, r // W * G
                        for it in geo['items']:
                            if soft(it) and LAYERS[li] in it['layers'] and abs(it['at'][0] - x) < 25 and it['net'] not in hits \
                                    and it['net'] not in crossed_all and it['net'] != net:
                                for p in it['tf'][LAYERS[li]]:
                                    if len(p) >= 3 and inside(x, y, p):
                                        hits[it['net']] = (LAYERS[li], round(x, 1), round(y, 1))
                crossed_all |= set(hits)
                print('%s: in the way: %s' % (net, ', '.join('%s (%d items, %s d %.1f u %.1f)' % (
                    n, size[n], *hits[n]) for n in sorted(hits)) or 'nothing'), flush=True)
            # into tracks (runs on one layer, corners only) and vias (a change of layer)
            runs, cur = [], [path[0]]
            for a, b in zip(path, path[1:]):
                if a // N != b // N:
                    runs.append(cur); cur = [b]
                    r = a % N
                    one['vias'].append({'net': net, 'at': [round(r % W * G, 4), round(r // W * G, 4)]})
                    extra.append((net, None, [(r % W, r // W)]))
                else:
                    cur.append(b)
            runs.append(cur)
            length = 0.0
            for run in runs:
                li = run[0] // N
                pts = [((s % N) % W, (s % N) // W) for s in run]
                extra.append((net, li, pts))
                if len(pts) < 2:
                    continue
                keep = [pts[0]]
                for p, q, r in zip(pts, pts[1:], pts[2:]):
                    if (q[0] - p[0], q[1] - p[1]) != (r[0] - q[0], r[1] - q[1]):
                        keep.append(q)
                keep.append(pts[-1])
                length += sum(math.dist(a, b) for a, b in zip(keep, keep[1:])) * G
                one['tracks'].append({'net': net, 'layer': lay[li], 'width': rr.width(net),
                                      'pts': [[round(x * G, 4), round(y * G, 4)] for x, y in keep]})
            print('%s: piece %d joined, %.1f mm, %d vias, layers %s' % (
                net, c, length, len(runs) - 1, ' '.join('%s %.0f mm' % (lay[i], sum(
                    (len(r) - 1) * G for r in runs if r[0] // N == i)) for i in range(NL))), flush=True)
            # the joined piece is part of the target for the net's next piece
            tb = bytearray(tgt)
            for s in own[c].tolist() + path:
                tb[s] = 1
            tgt = bytes(tb)
    if breach:
        print('to rip: --rip=' + ','.join(sorted(crossed_all)))
        return
    json.dump(one, open(one_path, 'w'))
    into = next((a[7:] for a in sys.argv if a.startswith('--into=')), None)
    if into:
        r = json.load(open(into))
        r['tracks'] += [t for t in one['tracks'] if t['net'] in nets]; r['vias'] += [v for v in one['vias'] if v['net'] in nets]
        r['tracks'].sort(key=lambda t: (t['net'], t['layer'], t['pts'])); r['vias'].sort(key=lambda v: (v['net'], v['at']))
        json.dump(r, open(into, 'w'))
    if '--png' in sys.argv:
        for li, l in enumerate(LAYERS):
            im = Image.fromarray((~blk[li] * 255).astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
            for t in one['tracks']:
                if t['layer'] == l:
                    d.line([px(p) for p in t['pts']], fill=(255, 0, 0), width=3)
            im.save(os.path.join(work, 'one-%s.png' % l))


main()
