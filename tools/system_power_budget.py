# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""System supply budget (decision 96): runs both card budget scripts and adds them up.

Typical and worst case per rail for N channel cards plus the master, and the sizing figure
for the shared parts (power board converters, ribbon pins at the start of a chain): IC quiescent current at
typical x 1.5, use-dependent loads at their maximum. Also the load on the full-size brick, which every new channel
feature states when it is proposed (decision 231).
Usage: python3 tools/system_power_budget.py [raw rail, default 20]
"""
import re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
RAW=sys.argv[1] if len(sys.argv)>1 else "20"
def run(board):
    out=subprocess.run([sys.executable,str(ROOT/"hardware"/board/"scripts"/"power_budget.py"),RAW],
                       capture_output=True,text=True,check=True).stdout
    get=lambda k: tuple(float(x) for x in re.search(rf"^{k}: \+15 V (\d+) mA, -15 V (\d+) mA",out,re.M).groups())
    return {k:get(k) for k in ("typ","max","sizing")}
ch,ms=run("channel-card"),run("master")
for k in ("typ","max","sizing"):
    print(f"channel {k}: +15 V {ch[k][0]:.0f} mA, -15 V {ch[k][1]:.0f} mA; master {k}: +15 V {ms[k][0]:.0f} mA, -15 V {ms[k][1]:.0f} mA")
for n in (4,16):
    for k in ("typ","max","sizing"):
        p=n*ch[k][0]+ms[k][0]; m=n*ch[k][1]+ms[k][1]
        print(f"{n:2d} cards + master, {k:6s}: +15 V {p/1000:.2f} A, -15 V {m/1000:.2f} A, {(p+m)*float(RAW)/1000:.0f} W")
BRICK,ETA=221.0,0.90   # W, full-size brick GSM220B24-R7B (decisions 145, 231); conversion efficiency [estimate]
for k in ("typ","max","sizing"):
    w=(16*sum(ch[k])+sum(ms[k]))*float(RAW)/1000/ETA
    print(f"full-size brick, 16 cards + master, {k}: {w:.0f} W in, {100*w/BRICK:.0f} % of {BRICK:.0f} W [estimate]")
PINS=3   # conductors per rail on the 10-way power ribbon (decision 224; 2 on the former 8-way ribbon)
for n in (4,8):
    for k in ("typ","max","sizing"):
        print(f"power ribbon, {n} cards on {PINS} pins per rail, {k}: {n*max(ch[k])/PINS/1000:.2f} A per pin")
for k in ("typ","max","sizing"):
    print(f"power ribbon, master on {PINS} pins per rail, {k}: {max(ms[k])/PINS/1000:.2f} A per pin")
