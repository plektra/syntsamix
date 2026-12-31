# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""HPF sheet, reference netlist (decisions 217, 220; circuit and values [proposed] until breadboard test 15).

A 12 dB/oct state-variable high-pass beside the ladder: per side a summer, two integrators and an inverter
(TL072 halves) around three SSI2162 cells (integrator 1, integrator 2, damping), as simulation/filter/hpf.py.
U611 holds both sides' integrator 1 cells; U612 (L) and U613 (R) hold a side's integrator 2 and damping cells,
which must match (README, "SSI2162 facts"). U620 selects LPF or HPF ahead of the bypass switch U108.
The drawing is hpf_wired.py; check_netlist.py hpf.json compares the two pin by pin.
"""
import json,os
R0805="Resistor_SMD:R_0805_2012Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
SO8="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"; SO16="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"; SSOP10="Package_SO:SSOP-10_3.9x4.9mm_P1.00mm"
syms=[];nets={}
def S(lib,name,ref,val,x,y,fp,pn,unit=None,props=None):
    d={"library":lib,"symbol_name":name,"reference":ref,"value":val,"x_mm":x,"y_mm":y,"footprint":fp,"properties":{"ProjectPN":pn,**(props or {})}}
    if unit: d["unit"]=unit
    syms.append(d)
def N(net,*pins):
    for p in pins:
        r,n=p.split('.'); nets.setdefault(net,[]).append({"ref":r,"pin":n})
def R(ref,val,pn,a,b): S("Device","R",ref,val,0,0,R0805,pn); N(a,ref+".1"); N(b,ref+".2")
def C(ref,val,pn,a,b): S("Device","C",ref,val,0,0,C0805,pn); N(a,ref+".1"); N(b,ref+".2")
def CP(ref,a,b): S("Device","C_Polarized",ref,"10u 35V",0,0,"Capacitor_SMD:CP_Elec_5x5.4","SX-C-024"); N(a,ref+".1"); N(b,ref+".2")
def D(ref,k,a): S("Device","D",ref,"1N4148W",0,0,"Diode_SMD:D_SOD-123","SX-D-003"); N(k,ref+".1"); N(a,ref+".2")   # pin 1 = cathode
def OA(ref,inn,inp,out,half):
    S("Amplifier_Operational","TL072",ref,"TL072",0,0,SO8,"SX-IC-007",half)
    m,p,o=(("2","3","1") if half==1 else ("6","5","7")); N(inn,f"{ref}.{m}"); N(inp,f"{ref}.{p}"); N(out,f"{ref}.{o}")
def VCA(ref,a_in,a_ctl,a_out,b_in,b_ctl,b_out):
    # SSI2162 Rev 1.2: 1 MODE (open = Class AB), 2 IN A, 3 VC A, 4 OUT A, 5 GND, 6 V-, 7 OUT B, 8 VC B, 9 IN B, 10 V+
    S("syntsamix","SSI2162",ref,"SSI2162",0,0,SSOP10,"SX-IC-002",props={"Assembly":"hand (decision 155)"})
    N(a_in,ref+".2"); N(a_ctl,ref+".3"); N(a_out,ref+".4"); N(b_in,ref+".9"); N(b_ctl,ref+".8"); N(b_out,ref+".7")
    N("+15V",ref+".10"); N("-15V",ref+".6"); N("AGND",ref+".5")
# ---------------- per side: o = reference offset, sum/int = the side's two TL072s, sel = (U620 HPF unit pins, LPF unit pins) as (IN, D, S)
def side(P,o,sumr,intr,cell,sel_hp,sel_lp):
    r=lambda n:f"R{n+o}"; c=lambda n:f"C{n+o}"; d=lambda n:f"D{n+o}"; n=lambda x:f"{P}_{x}"
    # summer: HPN = -(input + LP); inverter: HP = -HPN, the output, in the input's polarity
    R(r(601),"10k","SX-R-002",n("FAC"),n("HS1")); R(r(602),"10k","SX-R-002",n("HLP"),n("HS1")); R(r(603),"10k","SX-R-002",n("HS1"),n("HPN"))
    OA(sumr,n("HS1"),"AGND",n("HPN"),1)
    R(r(604),"10k","SX-R-002",n("HPN"),n("HS4")); R(r(605),"10k","SX-R-002",n("HS4"),n("HP"))
    OA(sumr,n("HS4"),"AGND",n("HP"),2)
    # integrator 1 (cell in U611): band-pass; input network 100R + 2n2 as on the Level sheet; limiter from the band-pass
    R(r(606),"10k","SX-R-002",n("HPN"),n("HA1")); R(r(607),"100","SX-R-001",n("HA1"),n("HC1")); C(c(601),"2n2 C0G","SX-C-009",n("HC1"),"AGND")
    R(r(608),"10k","SX-R-002",n("HBP"),n("HLX")); R(r(609),"5k6","SX-R-119",n("HLX"),"AGND")
    D(d(601),n("HLX"),n("HA1")); D(d(602),n("HA1"),n("HLX"))
    C(c(602),"15n C0G","SX-C-030",n("HB1"),n("HBP")); R(r(610),"10M","SX-R-052",n("HB1"),n("HBP"))   # R610: DNP
    OA(intr,n("HB1"),"AGND",n("HBP"),1)
    # integrator 2 with regeneration, and the damping cell from the output: low-pass
    R(r(611),"10k","SX-R-002",n("HBP"),n("HA2")); R(r(612),"33k","SX-R-006",n("HPN"),n("HA2"))
    R(r(613),"100","SX-R-001",n("HA2"),n("HC2")); C(c(603),"2n2 C0G","SX-C-009",n("HC2"),"AGND")
    R(r(614),"6k2","SX-R-091",n("HP"),n("HAQ")); R(r(615),"100","SX-R-001",n("HAQ"),n("HCQ")); C(c(604),"2n2 C0G","SX-C-009",n("HCQ"),"AGND")
    VCA(cell,n("HA2"),"HVCF",n("HB2"),n("HAQ"),"HVCQ",n("HB2"))
    C(c(605),"15n C0G","SX-C-030",n("HB2"),n("HLP")); R(r(616),"10M","SX-R-052",n("HB2"),n("HLP"))   # R616: DNP
    OA(intr,n("HB2"),"AGND",n("HLP"),2)
    # output coupling pair (decision 161) and the LPF / HPF select: MODE_A high = HPF (DG413 SW1, SW4 close on a high input)
    CP(c(606),n("HP"),n("HPM")); CP(c(607),n("HPO"),n("HPM")); R(r(617),"100k","SX-R-007",n("HPO"),"AGND")
    for (unit,pin_in,pin_d,pin_s),src in ((sel_hp,"HPO"),(sel_lp,"FILT")):
        S("Analog_Switch","DG413xY","U620","DG413DY",0,0,SO16,"SX-IC-005",unit)
        N("MODE_A",f"U620.{pin_in}"); N(n("FSEL"),f"U620.{pin_d}"); N(n(src),f"U620.{pin_s}")
side("L",0,"U601","U602","U612",(1,1,2,3),(4,16,15,14))
side("R",30,"U603","U604","U613",(2,8,7,6),(3,9,10,11))
# ---------------- shared
VCA("U611","L_HA1","HVCF","L_HB1","R_HA1","HVCF","R_HB1")
# cutoff: FCV through 3k6 into the four integrator control pins (5k each) with 620R to AGND: 198 mV per octave
R("R661","3k6","SX-R-118","FCV","HVCF"); R("R662","620","SX-R-057","HVCF","AGND")
R("R663","12k","SX-R-008","+15V","HVCF")   # DNP: control offset for smaller integrator capacitors (12k for 3n3, 6k8 for 1n)
# damping control: HVCQ = HVCF + 0.025 (QW + 13.8 V) + 0.050 (QLIM + 13.8 V), the offset from +15 V; x 1.147 after the mix
R("R664","100k","SX-R-007","HVCF","HQP")
R("R665","1M","SX-R-060","+15V","HQ15"); R("R666","470k","SX-R-048","HQ15","HQP")
R("R667","2M","SX-R-120","QLIM","HQP")
R("R668","2M","SX-R-120","QW","HQW"); R("R669","2M","SX-R-120","HQW","HQP")
R("R670","150k","SX-R-098","HQN","AGND"); R("R671","22k","SX-R-047","HQN","HVCQ")
OA("U605","HQN","HQP","HVCQ",1)
OA("U605","HSPARE","AGND","HSPARE",2)   # unused half as a follower on AGND
# HPF button: logic only (decision 152), 10k into the DG413 inputs (invariant 10)
S("Switch","SW_Push_DPDT","SW601","HPF (latching)",0,0,"syntsamix:SW_Latching_8.5x8.5mm_CW_GPBS850L","SX-SW-001")
N("+5V_SW","SW601.2"); N("MODE","SW601.3"); N("PGND","SW601.5"); N("MODE_LEDK","SW601.6")
S("Device","LED","D661","HPF LED",0,0,"LED_SMD:LED_0805_2012Metric","SX-D-017"); N("MODE_LEDK","D661.1"); N("MODE_LED","D661.2")
R("R672","100k","SX-R-007","PGND","MODE"); R("R673","10k","SX-R-002","MODE","MODE_A"); R("R674","12k","SX-R-008","+15V","MODE_LED")
for k,net in ((601,"HVCF"),(602,"HVCQ"),(603,"L_HP"),(604,"R_HP")):
    S("Connector","TestPoint",f"TP{k}",net,0,0,"TestPoint:TestPoint_Pad_D1.5mm","none (PCB test pad)"); N(net,f"TP{k}.1")
# power units
for u in ("U601","U602","U603","U604","U605"):
    S("Amplifier_Operational","TL072",u,"TL072",0,0,SO8,"SX-IC-007",3); N("+15V",u+".8"); N("-15V",u+".4")
S("Analog_Switch","DG413xY","U620","DG413DY",0,0,SO16,"SX-IC-005",5)
N("-15V","U620.4"); N("AGND","U620.5"); N("+5V_SW","U620.12"); N("+15V","U620.13")
# decoupling: 100n from each rail per IC (9 ICs)
k=671
for i in range(9):
    C(f"C{k}","100n","SX-C-002","+15V","AGND"); k+=1
    C(f"C{k}","100n","SX-C-002","-15V","AGND"); k+=1
C("C689","100n","SX-C-002","+5V_SW","AGND")   # U620's logic supply pin 12 (decisions 257, 259)
HIER={"L_FAC":"input","R_FAC":"input","L_FILT":"input","R_FILT":"input","FCV":"input","QW":"input","QLIM":"input","L_FSEL":"output","R_FSEL":"output"}
netl=[]
for n_,p in nets.items():
    d={"name":n_,"pins":p}
    if n_ in HIER: d.update(scope="hierarchical",shape=HIER[n_])
    elif n_ not in ("+15V","-15V","+5V","+5V_SW","AGND","PGND"): d["scope"]="local"
    netl.append(d)
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')+'/'
os.makedirs(T,exist_ok=True)
json.dump({"symbols":syms,"nets":netl},open(T+'hpf.json','w'),separators=(',',':'))
print(len(syms),"symbols",len(netl),"nets")
for n_,p in nets.items():
    if len(p)<2 and n_ not in HIER: print("single-pin net",n_,p)
