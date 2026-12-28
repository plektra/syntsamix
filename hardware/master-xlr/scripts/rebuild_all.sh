#!/bin/sh
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Redraw the schematic, check it, then rebuild the PCB from it and run DRC with schematic parity. KiCad must be closed.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); cd "$HERE"
PY=${PY:-$(ls -d ~/.cache/uv/archive-v0/*/bin/python 2>/dev/null | while read p; do "$p" -c "import mcp" 2>/dev/null && echo "$p" && break; done)}
KICAD_CLI=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
python3 xlr_build.py; python3 xlr_wired.py
"$PY" mcpcall.py build/calls_xlr_wired.json 2>/dev/null | grep -q "schematic was updated" || { echo "build failed"; exit 1; }
python3 post_wired.py ../master-xlr.kicad_sch 1 build/xlr_wired_extra.json reference/xlr_title.json >/dev/null
python3 root_fix.py
python3 check_netlist.py xlr.json
"$KICAD_CLI" sch erc -o build/erc.rpt ../master-xlr.kicad_sch >/dev/null 2>&1 || true
grep "ERC messages" build/erc.rpt
"$KPY" pcb_build.py
"$KICAD_CLI" pcb drc --severity-all --schematic-parity -o build/drc.rpt ../master-xlr.kicad_pcb | grep Found
