# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Headphones sheet reference netlist (build/headphones.json), written independently of the drawing.

Decisions 56, 84 and 94. A DG413 picks the source: MAIN_L/R_OUT while PFL_ACT is high,
the cue bus sums while any PFL (or SC listen) pulls PFL_ACT low. A dual 10 kΩ log volume
pot feeds the TPA6120A2 (TI SLOS431B) as non-inverting gain-2 stages: 51 Ω series input,
1 kΩ / 1 kΩ feedback, 39.2 Ω output resistors (2512 for the power). The third G6K relay
(coil on RLY_N from the Master out sheet) connects the amplifier to the 6.3 mm stereo jack;
released, both conductors go to AGND through 1 kΩ. The PFL-active LED sinks into PFL_ACT.
Beat LED (decision 216, simulation/beat): U753A sums both cue sides (22 kΩ each) as an inverting
half-wave rectifier with an averaging feedback (47 kΩ ∥ 1 µF), then 47 kΩ / 1 µF and 220 kΩ / 220 nF
(three poles near 3.3 Hz), 1 µF into 1 MΩ (0.16 Hz); U753B is a comparator with ±29 mV hysteresis
(100 kΩ / 220 Ω); Q751 switches the LED D755 from +5 V to PGND with 1 to 3 ms edges (C763),
Q752 holds it off while PFL_ACT is high (100 kΩ at its base, invariant 10).
References 751 onwards (the 7xx block is shared with the Master out sheet, which ends at 731).
"""
import json,os
nets={}
def N(net,*pins):
    for p in pins:
        r,q=p.split('.'); nets.setdefault(net,[]).append({"ref":r,"pin":q})
# ---------------------------------------------------------------- source switch (U751 DG413): NO = main (PFL_ACT high), NC = cue
N("MAIN_L_OUT","U751.2"); N("HP_L_SEL","U751.3","U97513.11","RV751.3"); N("CUE_L_SUM","U97513.10")
N("MAIN_R_OUT","U97512.6"); N("HP_R_SEL","U97512.7","U97514.14","RV751.6"); N("CUE_R_SUM","U97514.15")
N("PFL_S","U751.1","U97512.8","U97513.9","U97514.16"); N("PFL_ACT","D752.1","R775.1"); N("PFL_S","R775.2")   # 10k at the control pins (decision 210)
# ---------------------------------------------------------------- volume and TPA6120A2 (U752)
N("RV751_FRAME","RV751.MP","JP751.1"); N("AGND","JP751.2")   # pot frame to AGND by bridged solder jumper (decision 210)
N("AGND","RV751.1","RV751.4"); N("HP_L_W","RV751.2","R751.1"); N("HP_R_W","RV751.5","R755.1")
N("L_INP","R751.2","U752.4"); N("L_INN","U752.5","R752.1","R753.1"); N("AGND","R752.2"); N("L_AMP","U752.2","R753.2","R754.1")
N("R_INP","R755.2","U752.17"); N("R_INN","U752.16","R756.1","R757.1"); N("AGND","R756.2"); N("R_AMP","U752.19","R757.2","R758.1")
N("+15V","U752.3","U752.18","C751.1","C752.1","C755.1"); N("-15V","U752.1","U752.20","C753.1","C754.1","C756.2"); N("AGND","U752.21")
N("AGND","C751.2","C752.2","C753.2","C754.2","C755.2","C756.1")
# ---------------------------------------------------------------- relay K751 (pole 2 left/tip, pole 1 right/ring), header J751 for the panel jack (1 T, 2 R, 3 S)
N("HP_LO","R754.2","K751.5"); N("HP_RO","R758.2","K751.4")
N("HP_L","K751.6","J751.1"); N("HP_R","K751.3","J751.2"); N("AGND","J751.3")
for net,dp,dm in (("HP_L","D756","D757"),("HP_R","D758","D759")):   # J751 clamps to +-15 V (decision 210)
    N(net,f"{dp}.2",f"{dm}.1"); N("+15V",f"{dp}.1"); N("-15V",f"{dm}.2")
N("HP_GL","K751.7","R759.1"); N("HP_GR","K751.2","R760.1"); N("AGND","R759.2","R760.2")
N("K3P","K751.1","R761.1","D751.1"); N("+15V","R761.2"); N("RLY_N","K751.8","D751.2")
# ---------------------------------------------------------------- PFL-active LED
N("PFL_LEDA","D752.2","R762.2"); N("+5V","R762.1")
# ---------------------------------------------------------------- beat LED on the cue bus (decision 216)
N("CUE_L_SUM","R763.1"); N("CUE_R_SUM","R764.1"); N("BT_SUM","R763.2","R764.2","U753.2","D754.1","R765.1","C759.1"); N("AGND","U753.3")
N("BT_O1","U753.1","D753.1","D754.2"); N("BT_RECT","D753.2","R765.2","C759.2","R766.1","TP753.1")
N("BT_A","R766.2","C760.1","R767.1"); N("BT_B","R767.2","C761.1","C762.1"); N("BT_BP","C762.2","R768.1","U97532.6"); N("AGND","C760.2","C761.2","R768.2")
N("BT_HY","U97532.5","R769.1","R770.1"); N("AGND","R770.2"); N("BT_CMP","U97532.7","R769.2","R771.1")
N("BT_QB","R771.2","R772.1","C763.1","Q751.1","Q752.3"); N("PGND","R772.2","Q751.2","Q752.2")
N("BT_LK","Q751.3","C763.2","D755.1"); N("BT_LA","D755.2","R773.2"); N("+5V","R773.1")
N("PFL_ACT","R774.1"); N("BT_PB","R774.2","Q752.1")
N("+15V","U97533.8","C764.1"); N("-15V","U97533.4","C765.1"); N("AGND","C764.2","C765.2")
# ---------------------------------------------------------------- supplies
N("+15V","U97515.13","C757.1"); N("-15V","U97515.4","C758.1"); N("+5V","U97515.12"); N("AGND","U97515.5","C757.2","C758.2"); N("+5V","C766.1"); N("AGND","C766.2")   # DG413 logic supply pin 12 (decision 260)
N("HP_L_SEL","TP751.1"); N("HP_R_SEL","TP752.1")
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump({"nets":[{"name":k,"pins":v} for k,v in nets.items()]},open(T+'headphones.json','w'))
print(len(nets),"nets",sum(len(v) for v in nets.values()),"pins")
