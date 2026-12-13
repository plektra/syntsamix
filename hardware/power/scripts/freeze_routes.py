# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Freeze a reviewed board's autorouted copper as data (fixed_routes.json), so the build reproduces it.

Freerouting 2.5 under KiCad 10.0.6 no longer completes this board by itself (2026-12-12: every run left three to
eight small-signal connections open and split the PGND fill, also on the unchanged scripts). route_power.py lays
the frozen tracks and vias locked, beside its hand-routed power stage; Freerouting then routes only what a change
opens. Items in a zone being reworked are left out (--from-x: design x above which nothing is frozen).

Usage, KiCad closed, with KiCad's Python:
  <KiCad python> freeze_routes.py <reviewed board.kicad_pcb> [--from-x 232]
"""
import json, os, sys
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from placement import DX, DY

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = sys.argv[1]
    limit = float(sys.argv[sys.argv.index("--from-x") + 1]) if "--from-x" in sys.argv else 1e9
    board = pcbnew.LoadBoard(src)
    r = lambda v: round(pcbnew.ToMM(v), 4)
    tracks, vias = [], []
    for t in board.GetTracks():
        if t.IsLocked():   # the hand-routed power stage: route_power.py writes it itself
            continue
        layer = "F" if t.GetLayer() == pcbnew.F_Cu else "B"
        if t.GetClass() == "PCB_VIA":
            x, y = r(t.GetPosition().x) - DX, r(t.GetPosition().y) - DY
            if x <= limit:
                vias.append([t.GetNetname(), x, y, r(t.GetWidth(pcbnew.F_Cu)), r(t.GetDrill())])
        else:
            a = [r(t.GetStart().x) - DX, r(t.GetStart().y) - DY]; b = [r(t.GetEnd().x) - DX, r(t.GetEnd().y) - DY]
            if max(a[0], b[0]) <= limit:
                tracks.append([t.GetNetname(), r(t.GetWidth()), layer, a, b])
    out = os.path.join(HERE, "fixed_routes.json")
    json.dump({"source": os.path.basename(src), "from_x": None if limit == 1e9 else limit,
               "tracks": tracks, "vias": vias}, open(out, "w"), indent=0)
    print(f"frozen: {len(tracks)} track segments, {len(vias)} vias -> {out}")


if __name__ == "__main__":
    main()
