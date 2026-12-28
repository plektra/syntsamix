# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Write the physical stackup into the board setup (plain Python, KiCad closed):
  stackup.py [board, default ../channel-card.kicad_pcb]
pcbnew's stackup object is not scriptable (hardware/CLAUDE.md), so the block goes into the file as text; KiCad keeps
it on every later load and save. Run it again after the block is lost (a board file made from nothing).

The build is JLCPCB's standard 6-layer 1.6 mm board (decision 238), the one its order form calls "No requirement" and
its impedance page JLC06161H-3313 (jlcpcb.com/impedance, read 2026-12-28): 1 oz outer and 0.5 oz inner copper, a
3313 prepreg under each outer layer, two 0.55 mm cores and a 2116 prepreg in the middle, 1.538 mm of copper and
laminate. No net on the card needs a controlled impedance: the block records what is ordered and gives the layer
distances for coupling estimates (L1 to L2 and L5 to L6 0.099 mm, L3 to L4 0.109 mm, L2 to L3 and L4 to L5 0.55 mm).
Dielectric constants as that page lists them (prepreg 3313 4.1, 2116 4.16, core 4.6); solder mask 0.6 mil on a track.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PREPREG_3313 = ('prepreg', 0.0994, '3313', 4.1)
PREPREG_2116 = ('prepreg', 0.1088, '2116', 4.16)
CORE = ('core', 0.55, 'FR4', 4.6)
OUTER, INNER, MASK = 0.035, 0.0152, 0.015
COPPER = ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']
BETWEEN = [PREPREG_3313, CORE, PREPREG_2116, CORE, PREPREG_3313]
FINISH = 'ENIG'


def block():
    rows = ['(layer "F.SilkS" (type "Top Silk Screen"))', '(layer "F.Paste" (type "Top Solder Paste"))',
            '(layer "F.Mask" (type "Top Solder Mask") (thickness %g))' % MASK]
    for i, cu in enumerate(COPPER):
        rows.append('(layer "%s" (type "copper") (thickness %g))' % (cu, OUTER if i in (0, len(COPPER) - 1) else INNER))
        if i < len(BETWEEN):
            kind, t, material, er = BETWEEN[i]
            rows.append('(layer "dielectric %d" (type "%s") (thickness %g) (material "%s") (epsilon_r %g) (loss_tangent 0.02))'
                        % (i + 1, kind, t, material, er))
    rows += ['(layer "B.Mask" (type "Bottom Solder Mask") (thickness %g))' % MASK,
             '(layer "B.Paste" (type "Bottom Solder Paste"))', '(layer "B.SilkS" (type "Bottom Silk Screen"))',
             '(copper_finish "%s")' % FINISH, '(dielectric_constraints no)']
    return '\t\t(stackup\n' + ''.join('\t\t\t%s\n' % r for r in rows) + '\t\t)\n'


def main():
    pcb = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'channel-card.kicad_pcb')
    assert not os.path.exists(os.path.join(os.path.dirname(pcb), '~' + os.path.basename(pcb) + '.lck')), 'KiCad has the board open'
    s = open(pcb).read()
    i = s.index('\t(setup\n') + len('\t(setup\n')
    old = re.match(r'\t\t\(stackup\n(?:\t\t\t.*\n)*\t\t\)\n', s[i:])
    s = s[:i] + block() + s[i + (old.end() if old else 0):]
    open(pcb, 'w').write(s)
    total = OUTER * 2 + INNER * 4 + sum(b[1] for b in BETWEEN)
    print('stackup %s: %d copper layers, %.4f mm copper and laminate, finish %s' % (
        'replaced' if old else 'written', len(COPPER), total, FINISH))


main()
