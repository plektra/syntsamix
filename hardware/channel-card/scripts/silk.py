# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card silkscreen (KiCad's Python, KiCad closed):
  silk.py [board, default ../channel-card.kicad_pcb] [--dry]
Writes the silkscreen texts into the board file and prints what found no room. It touches no copper. Run it after
every `placement.py --apply` (which resets the references) and before the board is checked or ordered; it removes its
own earlier texts first, so it can be run again at any time.

What is printed (the user, 2026-12-28):
- references only for the parts someone handles: through-hole parts, every IC, trimmers, jumpers, test points and
  connectors. The chip parts keep theirs hidden (JLCPCB places them from the position file);
- function labels: a test point's net name, a pot's value (which pot goes where), a trimmer's function, a jumper's
  name and what each position does (LABELS and ENDS below, from the symbols' values);
- the headers' names with a "1" at pin 1, and "±20 V, NOT EURORACK" at the power header (docs/CHAIN.md);
- the board block: name, revision and date, and JLCJLCJLCJLC where JLCPCB prints its order number.
Each text goes to the free spot nearest its part on the part's own side: clear of every pad and hole, of the bodies of
the parts on that side (text under a part cannot be read), of the board edge and of the texts placed before it, and
nearer to its own part than to any other part of its kind (a net name among the test points, a function among the
trimmers, jumpers and headers, a reference among the parts with the same letters), or it would name the wrong one. What finds no such
spot is left out and printed: the placement drawing names those.
Text is 1.0 mm high with 0.15 mm lines, 0.8 mm where 1.0 finds no room (JLCPCB's least: 0.8 mm and 0.15 mm).
"""
import math, os, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbroute_rules as rr

MM, FMM = pcbnew.ToMM, pcbnew.FromMM
SIZES = (1.0, 0.8)
LINE = 0.15
GAPS = (0.25, 0.6, 1.0, 1.5, 2.2, 3.0, 4.0, 5.5)
FAR = GAPS + (7.0, 9.0, 12.0)   # for the labels that must be on the board: trimmers, jumpers, the supply warning
PAD_CLEAR, TEXT_CLEAR, EDGE_CLEAR = 0.15, 0.15, 0.5
BLOCK = ['SYNTSAMIX CH CARD', 'r1 2026-12', 'JLCJLCJLCJLC']
# a part's function label, where the reference alone does not say what it is (a tuple: the shorter text is
# tried when the longer finds no room)
LABELS = {
    'RV101': ('L OFFSET', 'L OFS'), 'RV151': ('R OFFSET', 'R OFS'), 'RV182': 'V/OCT',
    'JP101': ('L DRIVE\n2x=MED', 'L DRIVE', 'L DRV'), 'JP151': ('R DRIVE\n2x=MED', 'R DRIVE', 'R DRV'),
    'JP102': 'L Q COMP', 'JP152': 'R Q COMP', 'JP182': ('RES LIMIT\nON=FULL', 'RES LIMIT', 'RES LIM\nON=FULL', 'RES\nLIMIT', 'RES\nLIM', 'RES LIM'), 'J301': 'AUX1', 'J302': 'AUX2',
    'J1': 'INPUT', 'J501': 'AUDIO', 'J503': '±20 V\nNOT EURORACK',
}
# texts at a pad: what the jumper position at that pad does, and pin 1 of the headers
ENDS = {
    'J301': {'1': 'PRE', '5': 'POST'}, 'J302': {'1': 'PRE', '5': 'POST'},
    'JP102': {'1': 'HALF', '3': 'FULL'}, 'JP152': {'1': 'HALF', '3': 'FULL'},
    'JP301': {'1': 'BUS', '3': 'FLT'},
    'J1': {'1': '1'}, 'J501': {'1': '1'}, 'J503': {'1': '1'},
}
POT_WORDS = ('TRIM', 'CUTOFF', 'RESONANCE', 'CV AMT', 'FADER', 'BALANCE', 'AUX1', 'AUX2', 'rev.')


def rect(bb, grow=0.0):
    return (MM(bb.GetLeft()) - grow, MM(bb.GetTop()) - grow, MM(bb.GetRight()) + grow, MM(bb.GetBottom()) + grow)


class Side:
    """The obstacles of one board side, in a 2 mm grid."""
    def __init__(self):
        self.cells = {}

    def add(self, r, tag=None):
        for i in range(int(r[0] // 2), int(r[2] // 2) + 1):
            for j in range(int(r[1] // 2), int(r[3] // 2) + 1):
                self.cells.setdefault((i, j), []).append((r, tag))

    def free(self, r, own=None):
        for i in range(int(r[0] // 2), int(r[2] // 2) + 1):
            for j in range(int(r[1] // 2), int(r[3] // 2) + 1):
                for o, tag in self.cells.get((i, j), ()):
                    if tag is not None and tag == own:
                        continue
                    if r[0] < o[2] and o[0] < r[2] and r[1] < o[3] and o[1] < r[3]:
                        return False
        return True


def main():
    pcb = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(HERE, '..', 'channel-card.kicad_pcb'))
    assert not os.path.exists(os.path.join(os.path.dirname(pcb), '~' + os.path.basename(pcb) + '.lck')), 'KiCad has the board open'
    b = pcbnew.LoadBoard(pcb)
    edge = b.GetBoardEdgesBoundingBox()
    E = rect(edge, -EDGE_CLEAR)
    sides = {pcbnew.F_Cu: Side(), pcbnew.B_Cu: Side()}
    SILK = {pcbnew.F_Cu: pcbnew.F_SilkS, pcbnew.B_Cu: pcbnew.B_SilkS}
    fps = sorted(b.GetFootprints(), key=lambda f: f.GetReference())
    court = {}
    for f in fps:
        ref = f.GetReference()
        for p in f.Pads():
            r = rect(p.GetBoundingBox(), PAD_CLEAR)
            for l in sides:
                if p.IsOnLayer(l) or p.HasHole():
                    sides[l].add(r)
        c = f.GetCourtyard(f.GetLayer())
        body = rect(c.BBox()) if c.OutlineCount() else rect(f.GetBoundingBox(False))
        court[ref] = body
        # a part's own body hides text too, except a bare pad (test point, solder jumper)
        bare = ref.startswith('TP') or 'SolderJumper' in f.GetFPID().GetLibItemName().wx_str()
        sides[f.GetLayer()].add(body, ref if bare else None)
        for g in f.GraphicalItems():   # outline strokes that reach past the body (a header's pin 1 corner)
            if g.GetClass() == 'PCB_SHAPE' and g.GetLayer() in SILK.values() and g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                sides[f.GetLayer()].add(rect(g.GetBoundingBox(), 0.1))

    meter = pcbnew.PCB_TEXT(b)
    meter.SetTextThickness(FMM(LINE))

    def dims(text, size):
        meter.SetText(text); meter.SetTextSize(pcbnew.VECTOR2I(FMM(size), FMM(size))); meter.SetPosition(pcbnew.VECTOR2I(0, 0))
        bb = meter.GetBoundingBox()
        return MM(bb.GetWidth()) + 2 * TEXT_CLEAR, MM(bb.GetHeight()) * 0.78 + 2 * TEXT_CLEAR

    labelling = True   # the texts at a pad and the labels first, the references after them

    def kind(ref):
        return ('set' if ref in LABELS or ref in ENDS else ref.rstrip('0123456789')) if labelling else ref.rstrip('0123456789')

    def gap(a, c):
        return math.hypot(max(a[0] - c[2], c[0] - a[2], 0), max(a[1] - c[3], c[1] - a[3], 0))

    def mine(r, side, own):
        if own is None:
            return True
        d = gap(r, court[own])
        return all(gap(r, court[o]) >= d - 0.05 for o in named[side] if o != own and kind(o) == kind(own))

    def find(text, side, around, anchor, own=None, reach=GAPS):
        """-> (x, y, angle, size) of the free spot for the text nearest the anchor, round the rect, or None."""
        best = None
        for size in SIZES:
            w0, h0 = dims(text, size)
            for ang, (w, h) in ((0, (w0, h0)), (90, (h0, w0))):
                for g in reach:
                    x0, y0, x1, y1 = around[0] - g - w / 2, around[1] - g - h / 2, around[2] + g + w / 2, around[3] + g + h / 2
                    pts = []
                    n = max(1, int((x1 - x0) / 0.4))
                    pts += [(x0 + (x1 - x0) * i / n, y) for i in range(n + 1) for y in (y0, y1)]
                    n = max(1, int((y1 - y0) / 0.4))
                    pts += [(x, y0 + (y1 - y0) * i / n) for i in range(n + 1) for x in (x0, x1)]
                    for x, y in pts:
                        cost = math.hypot(x - anchor[0], y - anchor[1]) + (1.0 if ang else 0) + (1.2 if size < SIZES[0] else 0)
                        if best and cost >= best[0]:
                            continue
                        r = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                        if r[0] < E[0] or r[1] < E[1] or r[2] > E[2] or r[3] > E[3]:
                            continue
                        if sides[side].free(r, own) and mine(r, side, own):
                            best = (cost, x, y, ang, size, r)
        return best

    def style(t, side, x, y, ang, size):
        t.SetLayer(SILK[side]); t.SetVisible(True)
        t.SetTextSize(pcbnew.VECTOR2I(FMM(size), FMM(size))); t.SetTextThickness(FMM(LINE))
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        t.SetMirrored(side == pcbnew.B_Cu); t.SetKeepUpright(True)
        t.SetTextAngleDegrees(ang); t.SetPosition(pcbnew.VECTOR2I(FMM(x), FMM(y)))

    old = [d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetLayer() in SILK.values()]
    new, missing, small = [], [], 0

    def label(text, side, around, anchor, what, own=None, reach=GAPS):
        nonlocal small
        for text in ((text,) if isinstance(text, str) else text):
            s = find(text, side, around, anchor, own, reach)
            if s:
                break
        if not s:
            missing.append(what); return False
        _, x, y, ang, size, r = s
        t = pcbnew.PCB_TEXT(b); t.SetText(text); style(t, side, x, y, ang, size)
        new.append(t); sides[side].add(r); small += size < SIZES[0]
        return True

    handled = lambda f, ref: ref.startswith(('U', 'J', 'JP', 'TP', 'RV', 'SW')) or bool(f.GetAttributes() & pcbnew.FP_THROUGH_HOLE)
    shown = 0
    named = {l: [f.GetReference() for f in fps if f.GetLayer() == l and handled(f, f.GetReference())] for l in sides}
    centre = lambda r: ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    # In order of need: the texts at a pad, the labels that must be there (LABELS), the test points' names, the
    # references (a test point's last: its name says more), the pots' values
    for f in fps:
        ref = f.GetReference(); side = f.GetLayer()
        for pin, text in ENDS.get(ref, {}).items():
            pad = next(p for p in f.Pads() if p.GetNumber() == pin)
            at = (MM(pad.GetPosition().x), MM(pad.GetPosition().y))
            label(text, side, court[ref], at, '%s pin %s "%s"' % (ref, pin, text), ref)
    unnamed = set()   # these get their reference before the others, and from farther away

    def labels(want, reach):
        for f in fps:
            ref = f.GetReference(); side = f.GetLayer(); value = f.GetValue()
            text = LABELS.get(ref)
            if ref.startswith('TP'):
                text = value
            elif ref.startswith('RV') and not text:   # a panel pot: its value and taper, without the panel word
                for w in POT_WORDS:
                    value = value.replace(w, '')
                text = ' '.join(value.split())
            if text and want(ref):
                first = text if isinstance(text, str) else text[0]
                if not label(text, side, court[ref], centre(court[ref]), '%s "%s"' % (ref, first.replace('\n', ' / ')), ref, reach):
                    unnamed.add(ref)

    labels(lambda ref: ref in LABELS and ref != 'JP182', FAR)
    labels(lambda ref: ref == 'JP182', FAR)   # last: it has the most short forms, and took RV151's only spot
    labels(lambda ref: ref.startswith('TP'), GAPS)
    labelling = False   # from here on references: among the parts with the same letters
    hand = {f.GetReference() for f in fps if f.GetAttributes() & pcbnew.FP_THROUGH_HOLE}   # set and soldered by hand
    for f in sorted(fps, key=lambda f: (f.GetReference() not in unnamed, f.GetReference() not in hand, f.GetReference().startswith('TP'))):
        ref = f.GetReference(); side = f.GetLayer(); r = f.Reference()
        if not ref or ref.startswith('H') or not handled(f, ref):
            r.SetVisible(False); continue
        s = find(ref, side, court[ref], centre(court[ref]), ref, FAR if ref in unnamed or ref in hand else GAPS)
        if not s:
            r.SetVisible(False); missing.append(ref + ' reference'); continue
        _, x, y, ang, size, rc = s
        style(r, side, x, y, ang, size); sides[side].add(rc); shown += 1; small += size < SIZES[0]
    labelling = True
    labels(lambda ref: ref.startswith('RV') and ref not in LABELS, GAPS)
    # the board block: the free spot on the underside nearest the middle of the card
    mid = centre(rect(edge))
    for i, text in enumerate(BLOCK):
        w, h = dims(text, SIZES[0]); best = None
        for side in (pcbnew.B_Cu, pcbnew.F_Cu):
            x = E[0] + w / 2
            while x < E[2] - w / 2 and not best:
                y = E[1] + h / 2
                while y < E[3] - h / 2:
                    r = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                    c = abs(x - mid[0]) + (i * 400)   # scan order only: the first free column from the front
                    if sides[side].free(r):
                        best = (side, x, y, r); break
                    y += 0.5
                x += 0.5
            if best:
                break
        if not best:
            missing.append('board block "%s"' % text); continue
        side, x, y, r = best
        t = pcbnew.PCB_TEXT(b); t.SetText(text); style(t, side, x, y, 0, SIZES[0]); new.append(t); sides[side].add(r)
        print('  board block "%s": %s, d %.1f u %.1f' % (text, 'underside' if side == pcbnew.B_Cu else 'top', x - rr.X0, y - rr.Y0))

    print('silkscreen: %d references shown, %d labels, %d of them at %.1f mm, %d found no room' % (
        shown, len(new), small, SIZES[-1], len(missing)))
    for m in missing:
        print('  no room:', m)
    if '--dry' in sys.argv:
        return
    for t in new:
        b.Add(t)
    for t in old:
        b.Remove(t)
    pcbnew.SaveBoard(pcb, b)
    print('written:', pcb)


main()
