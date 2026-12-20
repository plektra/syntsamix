#!/bin/sh
# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Build the power board PCB from the scripts: placement.py --apply, route_power.py, autoroute.py, on a copy of the
# project; Freerouting differs from run to run, so take the first run with no DRC errors and nothing unconnected
# (silkscreen warnings aside, schematic parity on) and copy its board and project file in. KiCad must be closed.
# Usage: scripts/build_pcb.sh [max runs, default 5]
set -e
HERE=$(cd "$(dirname "$0")" && pwd); PROJ=$(dirname "$HERE")
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
KCLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
if pgrep -f 'KiCad.app/Contents/MacOS' >/dev/null; then echo "close KiCad first"; exit 1; fi
WORK=$(mktemp -d "${TMPDIR:-/tmp}/powerpcb.XXXXXX")
ln -s "$(dirname "$PROJ")/libs" "$WORK/libs"
n=1; max=${1:-5}
while [ "$n" -le "$max" ]; do
  R="$WORK/run$n"; mkdir -p "$R/scripts"
  cp "$PROJ"/power.kicad_pro "$PROJ"/power.kicad_pcb "$PROJ"/*.kicad_sch "$PROJ"/fp-lib-table "$R"/
  cp "$HERE"/placement.py "$HERE"/route_power.py "$HERE"/autoroute.py "$HERE"/fixed_routes.json "$R/scripts/"
  (cd "$R/scripts" && "$KPY" placement.py --apply && "$KPY" route_power.py "$R" && "$KPY" autoroute.py "$R") >"$R/build.log" 2>&1 || { echo "run $n: script failed, see $R/build.log"; exit 1; }
  "$KCLI" pcb drc --severity-error --severity-warning --schematic-parity -o "$R/drc.rpt" "$R/power.kicad_pcb" >/dev/null 2>&1 || true
  # not counted: silkscreen, and the library mismatch of J401/J402 (1.1 mm drills by intent, placement.py HEADER_DRILL)
  bad=$(awk '/^\[/ {if (h) c++; h = ($0 !~ /^\[silk_/); m = ($0 ~ /^\[lib_footprint_mismatch\]/)}
             m && /: Footprint J40[12]$/ {h = 0}
             /^\*\*/ {if (h) c++; h = 0; m = 0}
             END {if (h) c++; print c + 0}' "$R/drc.rpt")
  echo "run $n: $bad problems other than silkscreen and the J401/J402 drills"
  if [ "$bad" = 0 ]; then
    cp "$R/power.kicad_pcb" "$R/power.kicad_pro" "$PROJ"/
    echo "board written from run $n ($R)"; exit 0
  fi
  n=$((n + 1))
done
echo "no clean run in $max; boards and reports kept in $WORK"; exit 1
