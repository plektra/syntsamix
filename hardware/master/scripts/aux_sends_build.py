# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""AUX sends sheet reference netlist (build/aux_sends.json), written independently of the drawing.

Decisions 24 and 51. Per send n (references 6xx: send 1 from 601, send 2 from 621):
dual-gang 10 kΩ log master pot on the inverted bus sums AUXn_L/R_SUM (CCW = off),
inverting stages (47 kΩ / 47 kΩ, NE5532) restore polarity, impedance-balanced outputs
(tip through 100 Ω, ring through 100 Ω to AGND) on 6.3 mm TRS jacks on the rear output row board,
through the 26-pin ribbon header J603, which also carries the main outputs from the Master out sheet (decision 163).
L/MONO: the R jack's ring switch contact (RN) detects a plug; with R unplugged, analog
switch sections add the R wiper into the L stage and halve its feedback, so L carries
(L+R)/2. One DG413 (U641) serves both sends: send 2 on its normally closed sections
(units 3, 4, on at logic 0, driven by DET2), send 1 on its normally open sections
(units 1, 2, on at logic 1) driven by MONO1, DET1 inverted by Q601 (fee-free, replaces
the DG411; STATUS extended-part review item 4).
"""
import json,os
nets={}
def N(net,*pins):
    for p in pins:
        r,q=p.split('.'); nets.setdefault(net,[]).append({"ref":r,"pin":q})
DG={1:(("U641",2,3,1),("U96412",6,7,8)),2:(("U96413",10,11,9),("U96414",15,14,16))}   # (mono add, feedback halving): left, right, IN
for n,B in ((1,600),(2,620)):
    r=lambda k:f"R{B+k}"; U=f"U{B+1}"; U2=f"U9{B+1}2"; RV=f"RV{B+1}"
    # master pot
    N("AGND",f"{RV}.1",f"{RV}.4"); N(f"AUX{n}_L_SUM",f"{RV}.3"); N(f"AUX{n}_R_SUM",f"{RV}.6")
    N(f"L{n}_W",f"{RV}.2",r(1)+".1"); N(f"R{n}_W",f"{RV}.5",r(5)+".1",r(3)+".2")
    # L stage with mono switching
    N(f"L{n}_N",r(1)+".2",r(2)+".1",f"{U}.2"); N("AGND",f"{U}.3"); N(f"L{n}_O",f"{U}.1",r(2)+".2",r(4)+".2",r(7)+".1",f"TP{B+1}.1")
    (ma,ma_l,ma_r,ma_in),(fb,fb_l,fb_r,fb_in)=DG[n]
    N(f"L{n}_N",f"{ma}.{ma_l}",f"{fb}.{fb_l}"); N(f"L{n}_MX",f"{ma}.{ma_r}",r(3)+".1"); N(f"L{n}_FB",f"{fb}.{fb_r}",r(4)+".1")
    N("DET2_S" if n==2 else "MONO1",f"{ma}.{ma_in}",f"{fb}.{fb_in}")
    if n==2: N("DET2","R632.1"); N("DET2_S","R632.2")   # 10k at the DG413 control pins (decision 210)
    N(f"RV{B+1}_FRAME",f"RV{B+1}.MP",f"JP{B+1}.1"); N("AGND",f"JP{B+1}.2")   # pot frame to AGND by bridged solder jumper (decision 210)
    if n==1:   # DET1 inverter: high (mono) when R1 is unplugged
        N("DET1","R612.1"); N("Q1B","R612.2","Q601.1"); N("PGND","Q601.2"); N("MONO1","Q601.3","R613.2"); N("+5V","R613.1")
    # R stage
    N(f"R{n}_N",r(5)+".2",r(6)+".1",f"{U2}.6"); N("AGND",f"{U2}.5"); N(f"R{n}_O",f"{U2}.7",r(6)+".2",r(9)+".1",f"TP{B+2}.1")
    # outputs
    # jacks on the rear output row board (decision 163), reached through the ribbon header J603
    N(f"L{n}_T",r(7)+".2"); N(f"L{n}_RING",r(8)+".1"); N("AGND",r(8)+".2")
    for tip,dp,dm in ((f"L{n}_T",f"D{B+1}",f"D{B+2}"),(f"R{n}_T",f"D{B+3}",f"D{B+4}")):   # tip clamps to +-15 V (decision 210)
        N(tip,f"{dp}.2",f"{dm}.1"); N("+15V",f"{dp}.1"); N("-15V",f"{dm}.2")
    N(f"R{n}_T",r(9)+".2"); N(f"R{n}_RING",r(10)+".1"); N("AGND",r(10)+".2")
    N(f"DET{n}",r(11)+".2",f"C{B+1}.1"); N("+5V",r(11)+".1"); N("AGND",f"C{B+1}.2")
    # supplies
    N("+15V",f"U9{B+1}3.8",f"C{B+2}.1"); N("-15V",f"U9{B+1}3.4",f"C{B+3}.1"); N("AGND",f"C{B+2}.2",f"C{B+3}.2")
N("+15V","U96415.13","C642.1"); N("-15V","U96415.4","C643.1"); N("+5V","U96415.12"); N("AGND","U96415.5","C642.2","C643.2")
# ---------------------------------------------------------------- rear output ribbon J603 (decision 163), pin n = conductor n
# ground between pairs: main L, main R, send 1 L, send 1 R, send 2 L, send 2 R; then DET1, DET2 (R jack ring switch contacts)
for pin,net in ((2,"MAIN_L_HOT"),(3,"MAIN_L_COLD"),(5,"MAIN_R_HOT"),(6,"MAIN_R_COLD"),(8,"L1_T"),(9,"L1_RING"),(11,"R1_T"),(12,"R1_RING"),
                (14,"L2_T"),(15,"L2_RING"),(17,"R2_T"),(18,"R2_RING"),(20,"DET1"),(22,"DET2")): N(net,f"J603.{pin}")
N("AGND",*[f"J603.{p}" for p in (1,4,7,10,13,16,19,21,23,24,25,26)])
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump({"nets":[{"name":k,"pins":v} for k,v in nets.items()]},open(T+'aux_sends.json','w'))
print(len(nets),"nets",sum(len(v) for v in nets.values()),"pins")
