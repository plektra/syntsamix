# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Chain and power sheet reference netlist (build/chain.json), written independently of the drawing.

One audio (34-pin) and one power (10-pin, decision 224) header on the multi-drop chain cables
(docs/CHAIN.md, decision 175); the reserved filter buses FLT1/FLT2 go to the routing sheet (decision 192). LM317/LM337 make ±15.1 V from the raw ±20 V rails
(200 Ω / 2.2 kΩ, 10 µF on ADJ, protection diodes per the TI datasheets), a 78L05
behind 2 x 150 Ω (decision 193) makes +5 V for logic and LEDs, a zener from -15 V makes VEE (about -6.2 V) for the
routing CD4052Bs. Input capacitors return to PGND; dividers, output
capacitors and the rail clamp Schottkys return to AGND (grounding rules in CHAIN.md).
"""
import json,os
nets={}
def N(net,*pins):
    for p in pins:
        r,n=p.split('.'); nets.setdefault(net,[]).append({"ref":r,"pin":n})
AUDIO={2:"MAIN_L",4:"MAIN_R",6:"COMP_L",8:"COMP_R",10:"AUX1_L",12:"AUX1_R",14:"AUX2_L",16:"AUX2_R",
       18:"CUE_L",20:"CUE_R",22:"SC",24:"SC_ENV",26:"FLT1_L",28:"FLT1_R",30:"FLT2_L",32:"FLT2_R",34:"PFL_ACT"}   # FLT1/FLT2: reserved filter buses (decision 192)
for p in range(1,35,2): N("AGND",f"J501.{p}")
for p,net in AUDIO.items(): N(net,f"J501.{p}")
# power ribbon, 10-way since decision 224: 1-3 V-, 4-7 PGND, 8-10 V+ (docs/CHAIN.md)
N("-20V_RAW","J503.1","J503.2","J503.3"); N("PGND","J503.4","J503.5","J503.6","J503.7"); N("+20V_RAW","J503.8","J503.9","J503.10")
# +15 V: LM317 (1 ADJ, 2 VO, 3 VI)
N("+20V_RAW","U501.3","C501.1","C502.1","D501.1"); N("PGND","C501.2","C502.2")
N("+15V","U501.2","D501.2","R501.1","D502.1","C504.1","C505.1","D505.1")
N("ADJ_P","U501.1","R501.2","R502.1","C503.1","D502.2"); N("AGND","R502.2","C503.2","C504.2","C505.2","D505.2")
# -15 V: LM337 (1 ADJ, 2 VI, 3 VO)
N("-20V_RAW","U502.2","C506.2","C507.1","D503.2"); N("PGND","C506.1","C507.2")
N("-15V","U502.3","D503.1","R503.2","D504.2","C509.2","C510.1","D506.2")
N("ADJ_N","U502.1","R503.1","R504.2","C508.2","D504.1"); N("AGND","R504.1","C508.1","C509.1","C510.2","D506.1")
# +5 V: 78L05 (1 OUT, 2 GND, 3 IN)
# input through R506 + R507, 300 Ω, so the resistors take part of the heat (decision 193)
N("+15V","R506.1"); N("U503_MID","R506.2","R507.1"); N("U503_IN","R507.2","U503.3","C511.1"); N("PGND","U503.2","C511.2","C512.2"); N("+5V","U503.1","C512.1","R508.1"); N("+5V_SW","R508.2")   # R508 1k feeds the six switch chips (decision 259)
# VEE for the routing CD4052Bs (decision 183): about -6.2 V from -15 V through R505 and the zener D507
# (cathode pin 1 on AGND); the switches draw only leakage, so VDD - VEE stays near 11 V, under the 20 V limit
N("-15V","R505.1"); N("VEE","R505.2","D507.2","TP507.1"); N("AGND","D507.1")
# AGND-PGND stitching for ESD (decision 210): two 2.2 nF C0G 50 V (SX-C-009; decision 210 erratum); layout: one near the panel controls, one near J501/J503
for c in ("C513","C514"):
    N("AGND",f"{c}.1"); N("PGND",f"{c}.2")
# test pads
for tp,net in (("TP501","+20V_RAW"),("TP502","-20V_RAW"),("TP503","+15V"),("TP504","-15V"),("TP505","+5V"),("TP506","PGND")): N(net,f"{tp}.1")
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump({"nets":[{"name":k,"pins":v} for k,v in nets.items()]},open(T+'chain.json','w'))
print(len(nets),"nets",sum(len(v) for v in nets.values()),"pins")
