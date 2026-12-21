# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card routing, after fr_route.py: more heat vias in the regulator tab copper (decision 110), wherever the
finished routing leaves room. KiCad's Python:  stitch_tabs.py <work dir>
Reads <work>/proj/channel-card.kicad_pcb (a pcbroute_build.py result) and adds the vias to <work>/routes.json: run
pcbroute_build.py again afterwards. No via on an SMD pad; PITCH keeps copper between the holes in the AGND planes."""
import json, os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbroute_rules as rr

M, MM = pcbnew.FromMM, pcbnew.ToMM
PITCH, STEP = 1.6, 0.2
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
work = os.path.abspath(sys.argv[1])
b = pcbnew.LoadBoard(os.path.join(work, 'proj', 'channel-card.kicad_pcb'))
rj = os.path.join(work, 'routes.json')
r = json.load(open(rj))
R, C = M(rr.VIA / 2), M(rr.CLEARANCE + 0.01)
HOLE = M(rr.VIA_DRILL / 2 + 0.25 + 0.01)   # hole to hole 0.25 mm
pads = [p for f in b.GetFootprints() for p in f.Pads()]
tracks = list(b.GetTracks())
rules = [z for z in list(b.Zones()) + [z for f in b.GetFootprints() for z in f.Zones()] if z.GetIsRuleArea()]
for net, d0, d1, u0, u1 in rr.REG_COPPER:
    box = pcbnew.BOX2I(pcbnew.VECTOR2I(M(rr.X0 + d0 - 2), M(rr.Y0 + u0 - 2)), pcbnew.VECTOR2I(M(d1 - d0 + 4), M(u1 - u0 + 4)))
    near_p = [p for p in pads if p.GetBoundingBox().Intersects(box)]
    near_t = [t for t in tracks if t.GetBoundingBox().Intersects(box)]
    own = [t.GetPosition() for t in near_t if t.GetClass() == 'PCB_VIA' and t.GetNetname() == net]
    was = len(own)

    def ok(q):
        # inside the net's own copper on both of its layers, with the whole via pad
        if not all(any(f.Contains(pcbnew.VECTOR2I(q.x + dx, q.y + dy)) for f in fl)
                   for fl in (fills_b, fills_s) for dx, dy in ((0, 0), (R, 0), (-R, 0), (0, R), (0, -R))):
            return False
        if any((q.x - o.x) ** 2 + (q.y - o.y) ** 2 < M(PITCH) ** 2 for o in own):
            return False
        for p in near_p:
            for l in CU:
                if p.IsOnLayer(l) and p.GetEffectiveShape(l).Collide(q, R + C):
                    return False
            if p.HasHole() and p.GetEffectiveHoleShape().Collide(q, max(HOLE, R + M(0.26))):
                return False
        for t in near_t:
            if t.GetNetname() == net and t.GetClass() != 'PCB_VIA':
                continue
            if t.GetEffectiveShape().Collide(q, R + C):
                return False
        return not any(z.Outline().Collide(q, R) for z in rules)
    side = lambda l: [z.GetFilledPolysList(l) for z in b.Zones() if z.GetNetname() == net and z.IsOnLayer(l)]
    fills_b, fills_s = side(pcbnew.B_Cu), side(b.GetLayerID(rr.COMB_LAYER))
    for i in range(int((d1 - d0) / STEP) + 1):
        for j in range(int((u1 - u0) / STEP) + 1):
            d, u = round(d0 + i * STEP, 3), round(u0 + j * STEP, 3)
            q = pcbnew.VECTOR2I(M(rr.X0 + d), M(rr.Y0 + u))
            if ok(q):
                own.append(q); r['vias'].append({'net': net, 'at': [d, u]})
    print('%s: %d vias in the tab copper, was %d' % (net, len(own), was))
r['vias'].sort(key=lambda v: (v['net'], v['at']))
json.dump(r, open(rj, 'w'))
