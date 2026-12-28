# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card routing, step 2: Freerouting on the base board of pf_export.py. KiCad's Python, KiCad closed:
  fr_route.py <work dir> [--passes N] [--long-first] [--import-only] [--add] [--opt=<freerouting option> ...]
1 exports <work>/base.kicad_pcb as Specctra DSN with the widths of pcbroute_rules.py as net classes, and draws the
  board outline in by the edge rule (KiCad's export does not carry the 0.5 mm copper-to-edge rule),
2 runs Freerouting without its fanout stage (about 800 vias more), optimizer and automatic neckdown (tracks under
  the 0.15 mm rule), with --long-first in two stages; vias in SMD pads are switched off by name, because Freerouting
  allows them on the whole board when it sees the stitching vias in the regulators' tab pads; the locked copper (critical nets, stitching vias) is fixed for it,
3 imports the session, removes dangling ends and writes <work>/routes.json, the format pcbroute_build.py puts on the
  board. A run is not repeatable, so the kept result is the data (pcbroute_routes.json), not the run.
With --add the base is a routed board with new parts on it (placement.py --add and --apply, then pf_export.py
--keep): all its copper is fixed and only the open nets are routed. Tracks and vias in <work>/one.json (pf_one.py:
a long net that Freerouting finds no way for) are put on the base first, locked. routes.json is all the copper of
the result that a plain export does not hold, the old routes with the new, for a build in a second work folder
(pf_export.py without --keep; copy its base.kicad_pcb to <work>/plain.kicad_pcb before this step). The step prints
what changed against pcbroute_routes.json. Unlocking the old signal tracks for it was tried and dropped
(2026-12-28: two thirds of the old copper moved and the long nets stayed open).
Freerouting 2.6.0's command-line build: set FREEROUTING to its path if it is not in ~/.local/opt."""
import json, os, re, shutil, subprocess, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbroute_rules as rr

FR = os.environ.get('FREEROUTING', os.path.expanduser('~/.local/opt/freerouting-2.6.0/freerouting-cli'))
MM = pcbnew.ToMM
LONG = 60.0


def add_one(work):
    """--add: the tracks and vias of <work>/one.json onto the base board, locked."""
    oj, base = os.path.join(work, 'one.json'), os.path.join(work, 'base.kicad_pcb')
    if not os.path.exists(oj):
        return
    r, b, M = json.load(open(oj)), pcbnew.LoadBoard(base), pcbnew.FromMM
    have = {key(t) for t in b.GetTracks()}
    P = lambda p: pcbnew.VECTOR2I(M(rr.X0 + p[0]), M(rr.Y0 + p[1]))
    n = 0
    for t in r['tracks']:
        for a, e in zip(t['pts'], t['pts'][1:]):
            s = pcbnew.PCB_TRACK(b); s.SetStart(P(a)); s.SetEnd(P(e)); s.SetWidth(M(t['width']))
            s.SetLayer(b.GetLayerID(t['layer'])); s.SetNet(b.FindNet(t['net'])); s.SetLocked(True)
            if key(s) not in have:
                b.Add(s); n += 1
    for v in r['vias']:
        x = pcbnew.PCB_VIA(b); x.SetPosition(P(v['at'])); x.SetViaType(pcbnew.VIATYPE_THROUGH)
        x.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); x.SetWidth(pcbnew.F_Cu, M(rr.VIA)); x.SetDrill(M(rr.VIA_DRILL))
        x.SetNet(b.FindNet(v['net'])); x.SetLocked(True)
        if key(x) not in have:
            b.Add(x); n += 1
    pcbnew.SaveBoard(base, b)
    print('one.json: %d segments and vias put on the base' % n, flush=True)


def export(work, name='base'):
    pro = rr.netclasses(json.load(open(os.path.join(HERE, '..', 'channel-card.kicad_pro'))))
    json.dump(pro, open(os.path.join(work, name + '.kicad_pro'), 'w'), indent=2)
    b = pcbnew.LoadBoard(os.path.join(work, name + '.kicad_pcb'))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    dsn = os.path.join(work, 'in.dsn')
    assert pcbnew.ExportSpecctraDSN(b, dsn), 'DSN export'
    t = open(dsn).read()
    # the router keeps its clearance to the outline by itself: move the outline in by the rest of the edge rule
    k = rr.EDGE - rr.CLEARANCE + 0.005
    x0, x1, y0, y1 = [round(v * 1000) for v in (rr.X0 + k, rr.X0 + rr.L - k, rr.Y0 + k, rr.Y0 + rr.W - k)]
    new = '(boundary\n      (path pcb 0  %d %d  %d %d  %d %d  %d %d  %d %d)\n    )' % (
        x1, -y1, x0, -y1, x0, -y0, x1, -y0, x1, -y1)
    t, n = re.subn(r'\(boundary\s*\(path pcb 0[^)]*\)\s*\)', new, t)
    assert n == 1, 'boundary'
    open(dsn, 'w').write(t)
    print('classes:', re.findall(r'\(class (\S+)', t), flush=True)


def route(work, passes, opts):
    cfg = os.path.join(work, 'cfg'); os.makedirs(cfg, exist_ok=True)
    env = dict(os.environ, FREEROUTING__USAGE_AND_DIAGNOSTIC_DATA__DISABLE_ANALYTICS='true')
    with open(os.path.join(work, 'freerouting.txt'), 'w') as log:
        subprocess.run([FR, '--user_data_path=' + cfg, '--usage_and_diagnostic_data.disable_analytics=true',
                        '--gui.enabled=false', '-de', 'in.dsn', '-do', 'out.ses',
                        '--router.autorouter.max_passes=%d' % passes, '--router.optimizer.enabled=false'] + opts,
                       cwd=work, env=env, stdout=log, stderr=subprocess.STDOUT)
    print('unrouted by pass:', ' '.join(re.findall(r'\((\d+) unrouted and', open(os.path.join(work, 'freerouting.txt')).read())), flush=True)


def key(t):
    d = lambda p: (round(MM(p.x) - rr.X0, 4), round(MM(p.y) - rr.Y0, 4))
    if t.GetClass() == 'PCB_VIA':
        return ('v', t.GetNetname(), d(t.GetPosition()))
    return ('t', t.GetNetname(), t.GetLayer()) + tuple(sorted([d(t.GetStart()), d(t.GetEnd())]))


def session(work, clean=False):
    """Import, drop dangling ends, write routes.json. After a Remove KiCad's SWIG layer returns untyped objects for the
    rest of the process, a newly loaded board's too: save and start the script again (--clean) until none is left."""
    base, tmp = os.path.join(work, 'base.kicad_pcb'), os.path.join(work, 'session.kicad_pcb')
    add = os.path.exists(os.path.join(work, 'add'))
    fixed = {key(t) for t in pcbnew.LoadBoard(os.path.join(work, 'plain.kicad_pcb') if add else base).GetTracks()}
    b = pcbnew.LoadBoard(tmp if clean else base)
    if not clean:
        assert pcbnew.ImportSpecctraSES(b, os.path.join(work, 'out.ses')), 'SES import'
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.BuildConnectivity(); conn = b.GetConnectivity()
    dead = [t for t in b.GetTracks() if key(t) not in fixed and conn.TestTrackEndpointDangling(t, False)]
    if dead:
        print('dangling ends removed:', len(dead), flush=True)
        for t in dead:
            b.Remove(t)
        pcbnew.SaveBoard(tmp, b)
        os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), work, '--clean'])
    out, seen = {'tracks': [], 'vias': [], 'open': {}}, set(fixed)
    for t in b.GetTracks():
        k = key(t)
        if k in seen:
            continue
        seen.add(k)
        if k[0] == 'v':
            out['vias'].append({'net': k[1], 'at': list(k[2])})
        else:
            out['tracks'].append({'net': k[1], 'layer': b.GetLayerName(k[2]), 'width': round(MM(t.GetWidth()), 4),
                                  'pts': [list(k[3]), list(k[4])]})
    if add:   # what changed against the routes in the repository, by net
        old = json.load(open(os.path.join(HERE, 'pcbroute_routes.json')))
        ks = lambda r: ({('t', t['net'], t['layer']) + tuple(sorted(map(tuple, t['pts']))) for t in r['tracks']}
                        | {('v', v['net'], tuple(v['at'])) for v in r['vias']})
        a, e = ks(old), ks(out)
        nets = lambda s: ', '.join('%s (%d)' % (n, sum(1 for k in s if k[1] == n)) for n in sorted({k[1] for k in s}))
        print('kept %d of %d old segments and vias' % (len(a & e), len(a)), flush=True)
        print('gone:', nets(a - e) or 'none', flush=True); print('new:', nets(e - a) or 'none', flush=True)
    out['tracks'].sort(key=lambda t: (t['net'], t['layer'], t['pts'])); out['vias'].sort(key=lambda v: (v['net'], v['at']))
    json.dump(out, open(os.path.join(work, 'routes.json'), 'w'))
    print('fixed %d, new segments %d, vias %d, unconnected %d' % (
        len(fixed), len(out['tracks']), len(out['vias']), b.GetConnectivity().GetUnconnectedCount(True)), flush=True)


def long_first(work, opts):
    """First stage: only the nets that run far along the card (LONG mm or more), alone; their tracks then lie on the
    board unlocked when all nets are routed. Routed with the rest, these were the ones left open."""
    b = pcbnew.LoadBoard(os.path.join(work, 'base.kicad_pcb'))
    span = {}
    for f in b.GetFootprints():
        for p in f.Pads():
            span.setdefault(p.GetNetname(), []).append(MM(p.GetPosition().x))
    keep = {n for n, x in span.items() if n and max(x) - min(x) >= LONG and not rr.tie_kind(n)}
    dsn = os.path.join(work, 'in.dsn'); full = open(dsn).read()
    cut = lambda m: m.group(0) if m.group(1).strip('"') in keep else '(net %s\n    )' % m.group(1)
    t, n = re.subn(r'\(net ("[^"]*"|\S+)\s*\(pins[^)]*\)\s*\)', cut, full)
    assert n > 100, 'network section'
    open(dsn, 'w').write(t)
    print('long nets first:', len(keep), flush=True)
    route(work, 15, opts)
    b = pcbnew.LoadBoard(os.path.join(work, 'base.kicad_pcb'))
    assert pcbnew.ImportSpecctraSES(b, os.path.join(work, 'out.ses')), 'SES import'
    pcbnew.SaveBoard(os.path.join(work, 'long.kicad_pcb'), b)
    shutil.copy(os.path.join(work, 'freerouting.txt'), os.path.join(work, 'freerouting-long.txt'))
    export(work, 'long')


def main():
    work = os.path.abspath(sys.argv[1])
    passes = int(sys.argv[sys.argv.index('--passes') + 1]) if '--passes' in sys.argv else 100
    if '--add' in sys.argv:   # kept as a file: session() starts the script again without the arguments
        open(os.path.join(work, 'add'), 'w').close()
    if '--clean' not in sys.argv and '--import-only' not in sys.argv:
        opts = ['--router.fanout.enabled=false', '--router.automatic_neckdown=false',
                '--router.autorouter.via_touching_pad=false', '--router.scoring.via_costs=25'] + [a[6:] for a in sys.argv if a.startswith('--opt=')]
        if '--add' in sys.argv:
            add_one(work)
        export(work)
        if '--long-first' in sys.argv:
            long_first(work, opts)
        route(work, passes, opts)
    session(work, '--clean' in sys.argv)


main()
