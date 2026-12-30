# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Master XLR board, drawn with real wires on the root sheet (reference netlist: xlr_build.py)."""
import json,os
from schlayout import Sheet
WIRE="Connector_Wire:SolderWire-0.5sqmm_1x03_P4.6mm_D0.9mm_OD2.1mm"
s=Sheet()
for side,jx,jw,y,card in (("L","J1","J3",63.5,"J701"),("R","J2","J4",114.3,"J702")):
    x=s.place("Connector_Audio","NC3MAV",jx,"NC3MAV",101.6,y,0,fp="Connector_Audio:Jack_XLR_Neutrik_NC3MAV_Vertical",
              props={"ProjectPN":"SX-CONN-033","Manufacturer":"Neutrik","MPN":"NC3MAV","Supplier":"Mouser","SupplierPN":"568-NC3MAV",
                     "Note":f"Main output {side}; screwed to the rear piece from behind, 2 x A-SCREW-1-8 (decision 244)"})
    w=s.place("Connector_Generic","Conn_01x03",jw,f"MAIN {side} LEAD",152.4,y,0,fp=WIRE,
              props={"ProjectPN":"none (PCB wire pads)","Note":f"Free ends of the lead SX-CONN-021 from {card} on the master card: 1 AGND, 2 hot, 3 cold"})
    # hot: XLR pin 2 straight to pad 2; cold: XLR pin 3 under the symbol to pad 3
    m=(124.46,y); s.wire(x(2),m); s.wire(m,w(2)); s.label(f"MAIN_{side}_HOT",m,0)
    yc=y+12.7; m=(116.84,yc); s.wire(x(3),(x(3)[0],yc),m); s.wire(m,(142.24,yc),(142.24,w(3)[1]),w(3)); s.label(f"MAIN_{side}_COLD",m,0)
    # AGND: pin 1 and the shell contact G joined here, not on the frame
    xg,yg=x(1)[0]-10.16,y+17.78
    s.wire(x(1),(xg,y),(xg,yg)); s.wire(x("G"),(x("G")[0],yg),(xg,yg)); s.wire((xg,yg),(xg,yg+2.54)); s.power("GNDA",(xg,yg+2.54))
    g=(w(1)[0]-5.08,w(1)[1]); s.wire(w(1),g,(g[0],g[1]-5.08)); s.power("GNDA",(g[0],g[1]-5.08),180)
s.wire((60.96,142.24),(60.96,147.32)); s.power("PWR_FLAG",(60.96,142.24)); s.power("GNDA",(60.96,147.32))
HERE=os.path.dirname(os.path.abspath(__file__)); CARD=os.path.dirname(HERE)+'/'
T=os.path.join(HERE,'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump([["kicad_set_project",{"project_dir":CARD.rstrip('/'),"sch_file":CARD+'master-xlr.kicad_sch'}],["sch_build_circuit",s.build_args("A4")]],open(T+'calls_xlr_wired.json','w'))
json.dump({"no_connect":[]},open(T+'xlr_wired_extra.json','w'))
print(len(s.symbols),"symbols",len(s.wires),"wires")
