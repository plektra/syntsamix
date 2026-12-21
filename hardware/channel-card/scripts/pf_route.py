# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card routing: the project's own router (driver of pf_core.c), used for the critical nets (--critical) and
for the repair pass since the six-layer board of decision 238; fr_route.py routes the rest. Python 3 with numpy and pillow, and a C
compiler:
  pf_route.py <work dir> [--iters N] [--seed N] [--nets a,b] [--skip a,b] [--walk N] [--png] [--verbose]
Reads <work>/geo.json (pf_export.py), rasterizes the board at 0.05 mm into the router's maps and routes every net
with negotiated congestion: all nets may overlap at a rising price until none does; then the result is committed
(nets without a conflict as routed, the rest one by one against the committed copper, then rip-up and a random
walk). Writes <work>/routes.json ({'tracks': [{net, layer, width, pts}], 'vias': [{net, at}], 'open': {net: n}})
and, with --png, a picture per outer layer.
Rules (pcbroute_rules.py): tracks on F.Cu and B.Cu only, 0.15 mm track and clearance, 0.6/0.3 mm vias, 0.5 mm to the
edge, 0.25 mm to holes, no via on an SMD pad. A plane net (AGND, +15V, -15V) gets a stub and a via per pad: AGND
anywhere (solid planes), a rail only inside its own comb area, 0.5 mm from its outline. A pour on an outer layer (the
regulator tab copper) is closed to other nets except within 0.6 mm of a pad they must reach.
Taken from the author's ESP32-PDM project (hardware/pdm-4ch/scripts/pf_route.py) and changed for this board."""
import argparse, ctypes, json, math, os, subprocess, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

G = 0.05
L = ['F.Cu', 'planes', 'B.Cu']
HERE = os.path.dirname(os.path.abspath(__file__))
VIA_COST = 60.0          # a via = 3 mm of track
PLANE_INSET = 0.5        # a rail via's centre stays this far inside its L3 area
EDGE = 0.5
sys.path.insert(0, HERE)
import pcbroute_rules as rr   # noqa: E402
CLR = rr.CLEARANCE
HALF = rr.TRACK / 2            # half of the base track
VIA_R = rr.VIA / 2
# Plane copper narrower than WEB is a web (between the pins of a header that crosses a comb finger, or beside
# them); only the plane's own net may put a via within WEB_GUARD of it. Without the guard a foreign via's clearance
# hole cut a web in every run and left a tie or a whole finger on an island; at 2.0 mm the board no longer closed in
# 300 rounds; at 1.5 mm it closes and the planes stay whole. KiCad's DRC is the judge (unconnected items).
WEB, WEB_GUARD = 1.5, 0.35


def px(p):
    return (p[0] / G, p[1] / G)


class Maps:
    def __init__(self, geo):
        self.geo = geo
        self.W, self.H = int(round(geo['size'][0] / G)) + 1, int(round(geo['size'][1] / G)) + 1
        self.m = geo['margin']
        names = sorted({it['net'] for it in geo['items'] if it['net']} | {z['net'] for z in geo['zones'] if z['net']})
        self.nid = {n: i + 1 for i, n in enumerate(names)}
        self.build()

    def owner(self, draws):
        """draws: list of (net id, polygons). Returns int32 map: 0 none, id one net, -1 several nets."""
        draws = sorted(draws, key=lambda d: d[0])
        a = Image.new('I', (self.W, self.H), 0); b = Image.new('I', (self.W, self.H), 0)
        da, db = ImageDraw.Draw(a), ImageDraw.Draw(b)
        for i, pl in draws:
            for p in pl:
                if len(p) >= 3:
                    da.polygon([px(q) for q in p], fill=i)
        for i, pl in reversed(draws):
            for p in pl:
                if len(p) >= 3:
                    db.polygon([px(q) for q in p], fill=i)
        A, B = np.asarray(a, dtype=np.int32), np.asarray(b, dtype=np.int32)
        return np.where(A == B, A, -1)

    def mask(self, polys_list, ring=0.0):
        im = Image.new('1', (self.W, self.H), 0); d = ImageDraw.Draw(im)
        for pl in polys_list:
            for p in pl:
                if len(p) < 3:
                    continue
                pts = [px(q) for q in p]
                d.polygon(pts, fill=1)
                if ring > 0:
                    w = int(math.ceil(2 * ring / G)); r = ring / G
                    d.line(pts + [pts[0]], fill=1, width=w)
                    for x, y in pts:
                        d.ellipse([x - r, y - r, x + r, y + r], fill=1)
        return np.asarray(im, dtype=bool)

    def edge(self, e):
        k = int(math.ceil(e / G)); m = np.zeros((self.H, self.W), bool)
        m[:k + 1] = True; m[-k - 1:] = True; m[:, :k + 1] = True; m[:, -k - 1:] = True
        return m

    def erode(self, m, r):
        k = int(round(r / G))
        im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(2 * k + 1))
        return np.asarray(im) > 0

    def dilate(self, m, r):
        k = int(round(r / G))
        im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * k + 1))
        return np.asarray(im) > 0

    def build(self):
        geo, m = self.geo, self.m
        nid = lambda it: self.nid.get(it['net'], 0) or 30000   # no-net copper: an id no routed net has
        self.P, self.O, self.CM, self.Oraw = [None] * 3, [None] * 3, [None] * 3, [None] * 3
        self.stitched = [np.zeros((self.H, self.W), np.int32) for _ in range(3)]   # net id inside a stitched pour
        has_stitch = {it['net'] for it in geo['items'] if it.get('stitch')}
        for li in (0, 2):
            l = L[li]
            full, own, esc = [], [], []
            for it in geo['items']:
                if l in it['layers']:
                    full.append((nid(it), it['tf'][l]))
                    if it['cl']:
                        own.append((nid(it), it['raw'][l]))
                    if 'esc' in it:
                        esc.append(it['esc'][l])
                if 'hole_t' in it:   # a drilled hole blocks every layer, but not its own net
                    full.append((nid(it), it['hole_t']))
            F = self.owner(full)
            Pm = F.copy()
            Om = self.owner(own)
            rb_ = self.edge(EDGE + HALF + m)
            escm = self.mask(esc)
            for z in geo['zones']:
                if l not in z['layers']:
                    continue
                if z['kind'] == 'rule':
                    rb_ |= self.mask([z['poly']], HALF + m)
                elif z['kind'] == 'pour':   # closed to other nets (outline + zone clearance), own copper for its net
                    pid = self.nid[z['net']]
                    ring = self.mask([z['poly']], z['zc'] + HALF + m) & ~escm
                    # own copper only clear of the escapes: a track of the pour's net beside an escape is ordinary
                    # copper that other nets must see (it came 0.15 mm from a track inside an escape)
                    inside = self.mask([z['poly']]) & ~self.dilate(escm, 0.5)
                    Pm = np.where(ring & (F == 0), pid, np.where(ring & (F != pid), -1, Pm))
                    Om = np.where(inside & ((F == 0) | (F == pid)) & (Om == 0), pid, Om)
                    if z['net'] in has_stitch:
                        self.stitched[li][self.mask([z['poly']])] = pid
            Pm = np.where(rb_, -1, Pm)
            # own copper eroded by half a track: a track centre there keeps the track inside the copper
            Oe = np.where(self.erode(Om > 0, 0.1), Om, 0)   # 0.1: two cells, also for a 0.15 mm track
            self.P[li] = np.ascontiguousarray(Pm.astype(np.int16))
            self.O[li] = np.ascontiguousarray(Oe.astype(np.int16))
            self.Oraw[li] = Om
            self.CM[li] = np.ascontiguousarray(np.full((self.H, self.W), 16, np.uint8))
        # layer 1, the planes: only where a rail's via may land
        # the plane of each tie net: the largest piece of its fill (a small piece is an island round a pin)
        P1 = np.full((self.H, self.W), -1, np.int32)
        self.plane, islands = {}, []
        area = lambda p: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2
        for z in geo['zones']:
            if z['kind'] == 'plane' and geo.get('tie', {}).get(z['net']):
                pieces = sorted(z['fill'], key=area, reverse=True)
                self.plane[z['net']] = self.mask([pieces[:1]])
                islands += pieces[1:]
                if geo['tie'][z['net']] == 1:
                    P1[self.erode(self.plane[z['net']], PLANE_INSET)] = self.nid[z['net']]
        # a plane zone of higher priority cut into the comb (the -20V_RAW island): no rail via lands there
        for z in geo['zones']:
            if z['kind'] == 'plane' and z['layers'] == [rr.COMB_LAYER] and geo.get('tie', {}).get(z['net']) != 1:
                P1[self.mask([z['poly']], PLANE_INSET)] = -1
        self.P[1] = np.ascontiguousarray(P1.astype(np.int16))
        self.O[1] = np.zeros((self.H, self.W), np.int16)
        self.CM[1] = np.full((self.H, self.W), 16, np.uint8)
        vd, vblock = [], []
        for it in geo['items']:
            for l in it['layers']:
                vd.append((nid(it), it['v'][l]))
            if 'vpad' in it:
                vblock += [it['vpad'][l] for l in it['layers']]
            if 'hole_v' in it:   # hole to hole: closed to every via, its own net's too
                vblock.append(it['hole_v'])
        V = self.owner(vd)
        vb = self.mask(vblock) | self.edge(EDGE + VIA_R + m) | self.mask([islands], VIA_R)   # no via into a plane island
        for z in geo['zones']:
            if z['kind'] == 'rule':
                vb |= self.mask([z['poly']], VIA_R + m)
        VMm = np.where(vb, -1, V)
        # webs: where a plane is narrower than WEB (between the pins of a header that crosses a comb finger), a
        # foreign via's clearance hole would cut it and leave the copper behind it an island. Only the plane's own
        # net may put a via within WEB_GUARD of a web.
        for net, fill in self.plane.items() if WEB > 0 else ():
            web = fill & ~self.dilate(self.erode(fill, WEB / 2), WEB / 2)
            guard = self.dilate(web, WEB_GUARD)
            pid = self.nid[net]
            VMm = np.where(guard & (VMm == 0), pid, np.where(guard & (VMm > 0) & (VMm != pid), -1, VMm))
        for gd in geo.get('guards', []):   # L3 copper kept for its own net's vias (the comb's spines)
            guard = self.mask([gd['poly']], VIA_R + rr.ZONE_CLEARANCE)
            pid = self.nid[gd['net']]
            VMm = np.where(guard & (VMm == 0), pid, np.where(guard & (VMm > 0) & (VMm != pid), -1, VMm))
        self.VM = np.ascontiguousarray(VMm.astype(np.int16))
        # a via inside a foreign outer-layer pour: closed (the P maps close the pour to tracks; the via map follows)
        for li in (0, 2):
            closed = self.P[li]
            self.VM = np.where((closed != 0) & (self.VM == 0), closed, np.where((closed != 0) & (self.VM > 0) & (closed != self.VM), -1, self.VM)).astype(np.int16)
        self.VM = np.ascontiguousarray(self.VM)

    def cells(self, it):
        """states of an item's own copper (eroded where that leaves something, else its centre cell)"""
        out = []
        N = self.W * self.H
        for li in (0, 2):
            l = L[li]
            if l not in it['layers']:
                continue
            xs = [q[0] for p in it['raw'][l] for q in p]; ys = [q[1] for p in it['raw'][l] for q in p]
            if not xs:
                continue
            x0, x1 = max(int(min(xs) / G) - 1, 0), min(int(max(xs) / G) + 2, self.W)
            y0, y1 = max(int(min(ys) / G) - 1, 0), min(int(max(ys) / G) + 2, self.H)
            sub = self.O[li][y0:y1, x0:x1] == self.nid[it['net']]
            # only cells of this item (another pad of the net may be in the box): test against its polygon
            im = Image.new('1', (x1 - x0, y1 - y0), 0)
            for p in it['raw'][l]:
                ImageDraw.Draw(im).polygon([(q[0] / G - x0, q[1] / G - y0) for q in p], fill=1)
            sub = sub & np.asarray(im, dtype=bool)
            yy, xx = np.nonzero(sub)
            if len(yy) == 0:
                cx, cy = int(round(it['at'][0] / G)), int(round(it['at'][1] / G))
                self.O[li][cy, cx] = self.nid[it['net']]
                yy, xx = np.array([cy - y0]), np.array([cx - x0])
            out.append(li * N + (yy + y0) * self.W + (xx + x0))
        # a plated hole of a plane net that sits in its plane is connected there already; so is a pad in its net's
        # outer-layer pour when that pour is stitched into the plane (the regulator tab copper)
        tie = self.geo.get('tie', {}).get(it['net'], 0)
        if tie:
            cx, cy = int(round(it['at'][0] / G)), int(round(it['at'][1] / G))
            k = int(round(1.6 / G))   # a plated hole: its plane's copper within 1.6 mm of the centre (the spokes)
            near = self.plane[it['net']][max(cy - k, 0):cy + k + 1, max(cx - k, 0):cx + k + 1].any() if it['net'] in self.plane else False
            if it['kind'] == 'via':   # a via is in its plane only where the plane's copper really is (repair pass)
                if it['net'] in self.plane and self.plane[it['net']][cy, cx]:
                    out.append(np.array([N + cy * self.W + cx]))
            elif (it.get('tht') and near and (tie == 2 or (self.P[1][max(cy - k, 0):cy + k + 1, max(cx - k, 0):cx + k + 1] == self.nid[it['net']]).any())) or \
                    any(self.stitched[li][cy, cx] == self.nid[it['net']] for li in (0, 2) if L[li] in it['layers']):
                out.append(np.array([N + cy * self.W + cx]))
        return np.concatenate(out).astype(np.int32) if out else np.zeros(0, np.int32)


def load_core():
    so = os.path.join(HERE, 'build', 'pf_core.so')
    src = os.path.join(HERE, 'pf_core.c')
    os.makedirs(os.path.dirname(so), exist_ok=True)
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.check_call(['cc', '-O2', '-shared', '-fPIC', '-o', so, src])
    c = ctypes.CDLL(so)
    c.pf_route.argtypes = [ctypes.c_int, ctypes.c_float, ctypes.c_int, ctypes.c_float]
    c.pf_conflicts.argtypes = [ctypes.c_int, ctypes.c_float]
    c.pf_reach.restype = ctypes.c_long; c.pf_reach.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_long]
    return c


def simplify(pts):
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-9:
            out.append(b)
    out.append(pts[-1])
    return out


def emit(mp, name, width, legs):
    """legs (state arrays) -> tracks/vias in mm; a step onto layer 1 is the via of a tie"""
    N = mp.W * mp.H
    tracks, vias = [], []
    for leg in legs:
        run = []
        for s in leg:
            l, c = divmod(int(s), N)
            pt = (round((c % mp.W) * G, 3), round((c // mp.W) * G, 3))
            if run and run[0] != l:
                vias.append({'net': name, 'at': pt})
                if len(run) > 2:
                    tracks.append({'net': name, 'layer': L[run[0]], 'width': width, 'pts': simplify(run[1:])})
                run = []
            if not run:
                run = [l]
            run.append(pt)
        if len(run) > 2 and run[0] != 1:
            tracks.append({'net': name, 'layer': L[run[0]], 'width': width, 'pts': simplify(run[1:])})
    return tracks, vias


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('work'); ap.add_argument('--iters', type=int, default=60)
    ap.add_argument('--nets', default=''); ap.add_argument('--skip', default=''); ap.add_argument('--png', action='store_true')
    ap.add_argument('--seed', type=int, default=1); ap.add_argument('--walk', type=int, default=120)
    ap.add_argument('--verbose', action='store_true')
    ap.add_argument('--critical', action='store_true', help='only the critical nets of pcbroute_rules.py')
    a = ap.parse_args()
    t0 = time.time()
    geo = json.load(open(os.path.join(a.work, 'geo.json')))
    tie = geo.get('tie', {})
    mp = Maps(geo)
    print('maps %.0f s, grid %d x %d' % (time.time() - t0, mp.W, mp.H), flush=True)
    core = load_core()
    if a.critical:
        # the critical tracks are locked afterwards: keep them out of the way of the pads the later nets must leave
        # (a locked track along a chip's pin ends sealed U304's and U302's supply pins): four times the cost within
        # 1 mm of a pad of any other net
        crit = set(geo['critical'])
        for li in (0, 2):
            near = mp.mask([it['raw'][L[li]] for it in geo['items']
                            if it['kind'] == 'pad' and L[li] in it['layers'] and it['net'] not in crit], 1.0)
            mp.CM[li][near] = 64
    p16 = ctypes.POINTER(ctypes.c_int16); p8 = ctypes.POINTER(ctypes.c_uint8); i32 = ctypes.POINTER(ctypes.c_int32)
    cl = {}
    for it in geo['items']:
        if it['cl']:
            cl.setdefault(it['net'], {}).setdefault(it['cl'], []).append(it)
    cells = {n: {k: np.unique(np.concatenate([mp.cells(it) for it in its])) for k, its in d.items()} for n, d in cl.items()}
    # centre distances that are forbidden, in cells (the core forbids d <= D): track-track, track-via, via-via
    core.pf_set_rules(int(math.ceil((rr.TRACK + CLR) / G - 1e-9)), int(math.ceil((HALF + VIA_R + CLR) / G - 1e-9)),
                      int(math.ceil((rr.VIA + CLR) / G - 1e-9)))
    core.pf_init(mp.W, mp.H, *[x.ctypes.data_as(p16) for x in mp.P], *[x.ctypes.data_as(p16) for x in mp.O],
                 mp.VM.ctypes.data_as(p16), *[x.ctypes.data_as(p8) for x in mp.CM])
    want = set(geo['critical']) if a.critical else set(a.nets.split(',')) - {''}; skip = set(a.skip.split(',')) - {''}
    nets = []
    for n in sorted(cl):
        t = tie.get(n, 0)
        keys = sorted(cells[n])
        if a.critical and t:   # of a plane net only the supply pads named in the rules
            keys = [k for k in keys if any(x['ref'] in rr.CRITICAL_TIES for x in cl[n][k])]
            if not keys:
                continue
        elif (len(cl[n]) < 2 and not t) or (want and n not in want) or n in skip:
            continue
        w = geo['width'][n]
        # extra half width in cells, rounded up; a net wider than 0.4 mm gets one cell more: its diagonal runs
        # came 0.01-0.02 mm short to vias on the grid
        ni = core.pf_add_net(mp.nid[n], int(math.ceil((w - rr.TRACK) / 2 / G - 1e-9)) + (1 if w > 0.4 else 0), t)
        for k in keys:
            arr = np.ascontiguousarray(cells[n][k])
            core.pf_add_cluster(ni, len(arr), arr.ctypes.data_as(i32))
        core.pf_finalize(ni)
        nets.append({'name': n, 'i': ni, 'w': w, 'keys': keys, 'ncl': len(keys), 'links': len(keys) if t else len(keys) - 1})
    print('%d nets, %d links (%d of them plane ties)' % (len(nets), sum(n['links'] for n in nets),
          sum(n['links'] for n in nets if tie.get(n['name']))), flush=True)
    rng = np.random.default_rng(a.seed)

    def names(n, q):
        return [x['ref'] or x['kind'] + str(x['at']) for x in cl[n['name']][n['keys'][q]]][:4]

    pres, todo, bad, stuck = 0.5, list(nets), {}, 0
    for it in range(a.iters):
        order = sorted(todo, key=lambda n: rng.random())
        for n in order:
            n['fail'] = core.pf_route(n['i'], pres, 0, VIA_COST)
        bad = {}
        for n in nets:
            b = core.pf_conflicts(n['i'], min(0.2 + 0.05 * it, 1.5))
            if b:
                bad[n['name']] = b
        sealed = sum(n.get('fail', 0) for n in nets)
        if it == 0:
            for n in nets:
                for i in range(core.pf_nfail(n['i'])):
                    q = core.pf_fail_get(n['i'], i)
                    print('  sealed', n['name'], names(n, q), 'reach', core.pf_reach(n['i'], q, 200000), flush=True)
        print('round %d: %d nets conflict (%d cells), %d legs sealed, pres %.1f, %.0f s'
              % (it, len(bad), sum(bad.values()), sealed, pres, time.time() - t0), flush=True)
        if not bad:
            break
        # a few nets that keep trading the same cells: stop, the commit and rip-up below settle them
        stuck = stuck + 1 if len(bad) <= 3 else 0
        if stuck >= 20:
            break
        pres = min(pres * 1.25, 80.0)
        todo = [n for n in nets if n['name'] in bad]
    hot = {}
    for n in nets:
        buf = np.zeros(20000, np.int32)
        k = core.pf_conflict_cells(n['i'], buf.ctypes.data_as(i32), 20000)
        for j in range(k):
            c = int(buf[2 * j])
            key = (int((c % mp.W) * G // 4) * 4, int((c // mp.W) * G // 4) * 4)
            hot.setdefault(key, {}).setdefault(n['name'], 0); hot[key][n['name']] += 1
    json.dump([[k[0], k[1], v] for k, v in hot.items()], open(os.path.join(a.work, 'hot.json'), 'w'))
    for k, v in sorted(hot.items(), key=lambda kv: -sum(kv[1].values()))[:25]:
        print('  hot d %d-%d u %d-%d: %d cells' % (k[0], k[0] + 4, k[1], k[1] + 4, sum(v.values())),
              sorted(v, key=lambda q: -v[q])[:6])
    # commit: nets in conflict are taken off and put back one by one against the committed copper
    # greedy cover: take off the net with the most conflict cells per link until no two committed nets conflict
    conf = []
    while True:
        worst, wb = None, 0
        for n in nets:
            if n in conf:
                continue
            b = core.pf_conflicts(n['i'], 0.0) / max(n['links'], 1)
            if b > wb:
                worst, wb = n, b
        if worst is None:
            break
        core.pf_clear(worst['i']); conf.append(worst)
    print('commit: %d nets kept as routed, %d put back one by one' % (len(nets) - len(conf), len(conf)), flush=True)
    for n in sorted(conf, key=lambda n: (-n['w'], -n['ncl'])):   # wide and many-pin nets first: they have the least choice
        n['fail'] = core.pf_route(n['i'], 0.0, 1, VIA_COST)
    for rnd in range(3):   # a net that still has an open link is rerouted whole after each other failed net had its turn
        failed = [n for n in conf if core.pf_nfail(n['i'])]
        if not failed:
            break
        for n in failed:
            core.pf_route(n['i'], 0.0, 1, VIA_COST)

    def total_open():
        return sum(core.pf_nfail(n['i']) for n in nets)

    def trial(x, rp, rv, limit, accept_equal, order_rng=None):
        """route x across the committed nets, take the crossed ones off, put x in and them back"""
        before = total_open()
        for n in nets:
            core.pf_save(n['i'])
        core.pf_route(x['i'], float(rp), 0, VIA_COST * rv)
        blk = [n for n in nets if n is not x and core.pf_conflicts(n['i'], 0.0) > 0]
        ok = False
        if not blk and core.pf_nfail(x['i']) == 0 and core.pf_conflicts(x['i'], 0.0) == 0:
            ok = True   # the retry found a clean route by itself
        elif blk and len(blk) <= limit and core.pf_nfail(x['i']) == 0:
            for n in blk:
                core.pf_clear(n['i'])
            core.pf_route(x['i'], 0.0, 1, VIA_COST * rv)
            order = sorted(blk, key=lambda n: (-n['w'], -n['ncl']))
            if order_rng is not None:
                order = list(blk); order_rng.shuffle(order)
            for n in order:
                core.pf_route(n['i'], 0.0, 1, VIA_COST)
            ok = (total_open() <= before and core.pf_nfail(x['i']) == 0) if accept_equal else total_open() < before
        if a.verbose:
            print('  try %s: blockers %s -> open %d (was %d)' % (x['name'], [n['name'] for n in blk][:12], total_open(), before), flush=True)
        if not ok:
            for n in [x] + blk:
                core.pf_clear(n['i'])
            for n in [x] + blk:
                core.pf_restore(n['i'])
        return ok, before, blk

    print('after commit: open %d, %.0f s' % (total_open(), time.time() - t0), flush=True)
    # rip-up: kept only when fewer links stay open in total
    for rnd, (rp, rv) in enumerate([(4, 1), (12, 1), (2, 1), (30, 1), (6, 0.4), (20, 2.5), (1, 1), (60, 1), (8, 0.2), (3, 3)]):
        failed = [n for n in nets if core.pf_nfail(n['i'])]
        if not failed:
            break
        for x in failed:
            ok, before, blk = trial(x, rp, rv, 10, False)
            if ok:
                print('rip-up %d: %s in, moved %s; open %d -> %d' % (rnd, x['name'], [n['name'] for n in blk], before, total_open()), flush=True)
    # walk: a swap that leaves the count unchanged is accepted too, so the search can leave a dead end; a net just
    # put in is not ripped again for a few steps
    tabu = []
    for step in range(a.walk):
        if not total_open():
            break
        failed = [n for n in nets if core.pf_nfail(n['i']) and n['name'] not in tabu[-4:]]
        if not failed:
            tabu = []; continue
        x = failed[int(rng.integers(len(failed)))]
        rp, rv = [(4, 1), (12, 1), (2, 1), (30, 1), (6, 0.4), (20, 2.5), (1, 1), (8, 0.2)][int(rng.integers(8))]
        ok, before, blk = trial(x, rp, rv, 8, True, rng)
        if ok:
            tabu.append(x['name'])
            if total_open() < before:
                print('walk %d: %s in; open %d -> %d' % (step, x['name'], before, total_open()), flush=True)
    # straightening: staircases become a straight run and one diagonal where that stays legal (twice: the second
    # pass uses the room the first one freed)
    for rnd in range(2):
        ch = sum(core.pf_smooth(n['i']) for n in nets)
        bad = sum(core.pf_conflicts(n['i'], 0.0) for n in nets)
        print('straightened %d stretches, conflicts after %d' % (ch, bad), flush=True)
    out = {'tracks': [], 'vias': [], 'open': {}, 'open_pads': {}}
    for n in nets:
        legs = []
        for g in range(core.pf_nleg(n['i'])):
            arr = np.zeros(core.pf_leg_len(n['i'], g), np.int32); core.pf_leg_get(n['i'], g, arr.ctypes.data_as(i32))
            legs.append(arr)
        t, v = emit(mp, n['name'], n['w'], legs)
        out['tracks'] += t; out['vias'] += v
        nf = core.pf_nfail(n['i'])
        if nf:
            out['open'][n['name']] = nf
            out['open_pads'][n['name']] = [names(n, core.pf_fail_get(n['i'], i)) for i in range(nf)]
    seen, uniq = set(), []   # two legs of a net may end in the same via: keep one
    for v in out['vias']:
        k = (v['net'], round(v['at'][0] * 1000), round(v['at'][1] * 1000))
        if k not in seen:
            seen.add(k); uniq.append(v)
    out['vias'] = uniq
    json.dump(out, open(os.path.join(a.work, 'routes.json'), 'w'))
    length = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for t in out['tracks'] for p, q in zip(t['pts'], t['pts'][1:]))
    print('done: %d tracks (%.0f mm), %d vias, open %d links in %d nets, %.0f s'
          % (len(out['tracks']), length, len(out['vias']), sum(out['open'].values()), len(out['open']), time.time() - t0))
    for n, k in sorted(out['open'].items()):
        print('  open', n, k, out['open_pads'][n][:6])
    if a.png:
        col = {'F.Cu': (200, 50, 50), 'B.Cu': (60, 110, 220)}
        for li in (0, 2):
            l = L[li]
            base = np.zeros((mp.H, mp.W, 3), np.uint8) + 255
            base[mp.P[li] != 0] = (225, 225, 225); base[mp.P[li] == -1] = (170, 170, 170); base[mp.Oraw[li] > 0] = (120, 200, 120)
            im = Image.fromarray(base); d = ImageDraw.Draw(im)
            for t in out['tracks']:
                if t['layer'] == l:
                    d.line([px(p) for p in t['pts']], fill=col[l], width=int(round(t['width'] / G)))
            for v in out['vias']:
                x, y = px(v['at']); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(0, 0, 0))
            im.save(os.path.join(a.work, 'route-%s.png' % l))


if __name__ == '__main__':
    main()
