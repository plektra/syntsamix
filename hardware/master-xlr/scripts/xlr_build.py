# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Master XLR board reference netlist (build/xlr.json), written independently of the drawing.

Decision 244: two Neutrik NC3MAV main output XLRs (J1 left, J2 right), each on three wire pads
(J3 left, J4 right) for the free ends of the lead from J701/J702 on the master card.
Pad n = lead wire n = XLR pin n: 1 AGND, 2 hot, 3 cold. The G contact (mating shell, panel screws) joins pin 1.
"""
import json,os
nets={"MAIN_L_HOT":["J1.2","J3.2"],"MAIN_L_COLD":["J1.3","J3.3"],
      "MAIN_R_HOT":["J2.2","J4.2"],"MAIN_R_COLD":["J2.3","J4.3"],
      "AGND":["J1.1","J1.G","J2.1","J2.G","J3.1","J4.1"]}
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump({"nets":[{"name":k,"pins":[dict(zip(("ref","pin"),p.split('.'))) for p in v]} for k,v in nets.items()]},open(T+'xlr.json','w'))
print(len(nets),"nets",sum(len(v) for v in nets.values()),"pins")
