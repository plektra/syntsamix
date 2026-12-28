# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card routing, step 3: put the router's result on the base board and check it. KiCad's Python:
  pcbroute_build.py <work dir> [--land]
Adds <work>/routes.json (fr_route.py) to <work>/base.kicad_pcb (pf_export.py) as locked tracks and vias, fills the
zones, saves <work>/proj/channel-card.kicad_pcb beside a copy of the project and runs KiCad's DRC with schematic
parity on it. Prints the counts by type and writes <work>/drc.json. With --land the checked board replaces
../channel-card.kicad_pcb, but only when it has 0 DRC errors apart from ACCEPTED, parity 0 and 0 unconnected items
(KiCad closed), and the routes are kept as pcbroute_routes.json; a work folder without a routes.json of its own is
built from that file, so pf_export.py + pcbroute_build.py reproduce the board without a new router run.
Method from the author's ESP32-PDM project (hardware/pdm-4ch/scripts/build_routing.sh, pcbroute_build.py)."""
import collections, glob, json, os, shutil, subprocess, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbroute_rules as rr

PROJ = os.path.dirname(HERE)
NAME = 'channel-card'
CLI = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
M = pcbnew.FromMM
LAYER = {'F.Cu': pcbnew.F_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu, 'In3.Cu': pcbnew.In3_Cu, 'In4.Cu': pcbnew.In4_Cu,
         'B.Cu': pcbnew.B_Cu}   # the plane layers too: a lane of pf_one.py --lane
# DRC error types that do not stop a landing, each with its reason (STATUS.md, 2026-12-05)
ACCEPTED = {
    'lib_footprint_mismatch': 'J501/J503 drills 1.1 mm by intent (Wuerth)',
    'starved_thermal': 'a pin on the edge of its L3 area with one 0.4 mm spoke is connected (mA); listed in the build output',
    'items_not_allowed': 'the 3 mm barrel hole inside each CV jack footprint keep-out (Thonk asks for the hole)',
    'npth_inside_courtyard': 'the same two barrel holes',
}


def P(d, u):
    return pcbnew.VECTOR2I(M(rr.X0 + d), M(rr.Y0 + u))


def main():
    work = sys.argv[1]
    proj = os.path.join(work, 'proj')
    os.makedirs(proj, exist_ok=True)
    for f in glob.glob(os.path.join(PROJ, '*.kicad_sch')) + glob.glob(os.path.join(PROJ, '*.kicad_pro')) + \
            [os.path.join(PROJ, 'fp-lib-table'), os.path.join(PROJ, 'sym-lib-table')]:
        shutil.copy(f, proj)
    b = pcbnew.LoadBoard(os.path.join(work, 'base.kicad_pcb'))
    rj = os.path.join(work, 'routes.json')
    if not os.path.exists(rj):   # no new router run in this work folder: the result kept in the repository
        rj = os.path.join(HERE, 'pcbroute_routes.json')
    print('routes:', rj)
    r = json.load(open(rj))
    nt = 0
    for t in r['tracks']:
        net = b.FindNet(t['net']); lay = LAYER[t['layer']]
        for a, e in zip(t['pts'], t['pts'][1:]):
            s = pcbnew.PCB_TRACK(b); s.SetStart(P(*a)); s.SetEnd(P(*e)); s.SetWidth(M(t['width']))
            s.SetLayer(lay); s.SetNet(net); s.SetLocked(True); b.Add(s); nt += 1
    for v in r['vias']:
        x = pcbnew.PCB_VIA(b); x.SetPosition(P(*v['at'])); x.SetViaType(pcbnew.VIATYPE_THROUGH)
        x.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); x.SetWidth(pcbnew.F_Cu, M(rr.VIA)); x.SetDrill(M(rr.VIA_DRILL))
        x.SetNet(b.FindNet(v['net'])); x.SetLocked(True); b.Add(x)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    out = os.path.join(proj, NAME + '.kicad_pcb')
    pcbnew.SaveBoard(out, b)
    print('added', nt, 'segments,', len(r['vias']), 'vias ->', out, flush=True)
    rep = os.path.join(work, 'drc-report.json')
    subprocess.run([CLI, 'pcb', 'drc', '--schematic-parity', '--severity-all', '--format', 'json', '-o', rep, out],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = json.load(open(rep))
    err = collections.Counter(v['type'] for v in d.get('violations', []) if v['severity'] == 'error')
    warn = collections.Counter(v['type'] for v in d.get('violations', []) if v['severity'] != 'error')
    res = {'errors': dict(err), 'warnings': dict(warn), 'unconnected': len(d.get('unconnected_items', [])),
           'parity': len(d.get('schematic_parity', [])), 'router_open': r.get('open', {})}
    res['blocking'] = sum(n for t, n in err.items() if t not in ACCEPTED)
    json.dump(res, open(os.path.join(work, 'drc.json'), 'w'), indent=1)
    print('DRC errors', dict(err)); print('DRC warnings', dict(warn))
    for v in d.get('violations', []):
        if v['type'] == 'starved_thermal':
            print('  starved thermal:', v['items'][-1]['description'])
    print('unconnected %d, parity %d, blocking errors %d' % (res['unconnected'], res['parity'], res['blocking']))
    if '--land' in sys.argv:
        if res['blocking'] or res['unconnected'] or res['parity']:
            print('NOT landed: the build is not clean'); sys.exit(1)
        shutil.copy(out, os.path.join(PROJ, NAME + '.kicad_pcb'))
        if os.path.abspath(rj) != os.path.abspath(os.path.join(HERE, 'pcbroute_routes.json')):
            shutil.copy(rj, os.path.join(HERE, 'pcbroute_routes.json'))   # the board stays the output of the scripts
        print('landed:', os.path.join(PROJ, NAME + '.kicad_pcb'))


main()
