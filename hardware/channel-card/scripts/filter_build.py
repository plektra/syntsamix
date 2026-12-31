# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
import json,os
R0805="Resistor_SMD:R_0805_2012Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
PROV={"Note":"Provisional: set from the SSI2144 breadboard (simulation/filter/BREADBOARD.md)"}
syms=[];nets={}
def S(lib,name,ref,val,x,y,fp,pn,unit=None,props=None):
    d={"library":lib,"symbol_name":name,"reference":ref,"value":val,"x_mm":x,"y_mm":y,"footprint":fp,"properties":{"ProjectPN":pn,**(props or {})}}
    if unit: d["unit"]=unit
    syms.append(d)
def N(net,*pins):
    for p in pins:
        r,n=p.split('.'); nets.setdefault(net,[]).append({"ref":r,"pin":n})
def R(ref,val,pn,a,b,x,y,fp=R0805,props=None):
    S("Device","R",ref,val,x,y,fp,pn,props=props); N(a,ref+".1"); N(b,ref+".2")
def C(ref,val,pn,a,b,x,y,fp=C0805,props=None):
    S("Device","C",ref,val,x,y,fp,pn,props=props); N(a,ref+".1"); N(b,ref+".2")
def CP(ref,a,b,x,y):   # SX-C-024 back to back (decision 160): a on pin 1 (+), b on pin 2 (−, the shared middle)
    S("Device","C_Polarized",ref,"10u 35V",x,y,"Capacitor_SMD:CP_Elec_5x5.4","SX-C-024",props={"Manufacturer":"ROQANG","MPN":"RVT1V100M0505","Supplier":"LCSC","SupplierPN":"C72486"}); N(a,ref+".1"); N(b,ref+".2")
def CP47(ref,a,b,x,y):   # SX-C-032, 47 uF in the same can: the pairs that feed 10k or less (decision 249)
    S("Device","C_Polarized",ref,"47u 35V",x,y,"Capacitor_SMD:CP_Elec_5x5.4","SX-C-032",props={"Manufacturer":"ROQANG","MPN":"RVE1V470M0505","Supplier":"LCSC","SupplierPN":"C41435082"}); N(a,ref+".1"); N(b,ref+".2")
NE={"Manufacturer":"Texas Instruments"}
def ne(ref,unit,x,y,temp=None):
    S("Amplifier_Operational","NE5532",temp or ref,"NE5532",x,y,"Package_SO:SOIC-8_3.9x4.9mm_P1.27mm","SX-IC-004",unit,NE)
    return temp or ref
# ---------------- per side
def side(P,o,dy,ssi,ota_unit,ota_ref,ota_pins,pre,iv,post,dgA,dgB):
    # o: ref offset; dy: y offset
    r=lambda n:f"R{n+o}"; c=lambda n:f"C{n+o}"
    y=lambda v:v+dy
    CP47(c(101),f"{P}_PREFILT",f"{P}_FAC_M",36,y(70)); CP47(c(108),f"{P}_FAC",f"{P}_FAC_M",44,y(70))
    R(r(101),"10k","SX-R-002",f"{P}_FAC",f"{P}_PSUM",60,y(70))
    R(r(102),"10k","SX-R-002",f"{P}_PSUM",f"{P}_FIN",80,y(42))
    R(r(103),"16k","SX-R-005",f"{P}_PSUM",f"{P}_DRVA",100,y(42))
    jp=f"JP{101+o}"
    S("Connector_Generic","Conn_02x02_Odd_Even",jp,"DRIVE (fit both = MEDIUM)",125,y(42),"Connector_PinHeader_2.54mm:PinHeader_2x02_P2.54mm_Vertical","SX-CONN-004")
    N(f"{P}_DRVA",jp+".1"); N(f"{P}_FIN",jp+".2"); N(f"{P}_PGN",jp+".3"); N("AGND",jp+".4")
    u,pins=pre; N(f"{P}_PSUM",f"{u}.{pins[0]}"); N("AGND",f"{u}.{pins[1]}"); N(f"{P}_FIN",f"{u}.{pins[2]}")
    R(r(104),"18k","SX-R-092",f"{P}_FIN",f"{P}_SIN",120,y(75))
    R(r(105),"200","SX-R-010",f"{P}_SIN","AGND",140,y(90))
    R(r(106),"200","SX-R-010","AGND",f"{P}_SINN",140,y(118))
    U=ssi
    S("syntsamix","SSI2144",U,"SSI2144",175,y(85),"Package_SO:QSOP-16_3.9x4.9mm_P0.635mm","SX-IC-001",props={"Assembly":"hand (decision 155)","Manufacturer":"Sound Semiconductor","MPN":"SSI2144SS-TU","Supplier":"Electrokit","SupplierPN":"41019301"})
    for pn,net in ((1,"SIN"),(2,"SINN"),(3,"OUTI"),(15,"FC"),(14,"QP"),(13,"C1A"),(12,"C1B"),(11,"C2A"),(10,"C2B"),(6,"C3A"),(7,"C3B"),(4,"C4A"),(5,"C4B")):
        N(f"{P}_{net}",f"{U}.{pn}")
    N("+15V",U+".16"); N("-15V",U+".8"); N("AGND",U+".9")
    C(c(102),"6n8 C0G","SX-C-006",f"{P}_C1A",f"{P}_C1B",210,y(68))
    C(c(103),"6n8 C0G","SX-C-006",f"{P}_C2A",f"{P}_C2B",222,y(82))
    C(c(104),"6n8 C0G","SX-C-006",f"{P}_C3A",f"{P}_C3B",210,y(96))
    C(c(105),"560p C0G","SX-C-007",f"{P}_C4A",f"{P}_C4B",222,y(110))
    R(r(107),"13k","SX-R-011",f"{P}_QP","AGND",155,y(135))
    R(r(108),"820","SX-R-100",f"{P}_FC",f"{P}_TC",165,y(145),props={"Note":"Plain 820R: temperature compensation moved to the backlog (decision 141); with R122/R172 180R = 1k; fit a TFPT here to restore it"})
    R(r(122),"180","SX-R-090",f"{P}_TC","AGND",165,y(150),props={"Note":"With R108/R158 820R = 1k FREQ leg (decision 141)"})
    R(r(109),"1M","SX-R-060",f"{P}_FC",f"{P}_OFS",145,y(145))
    rv=f"RV{101+o}"
    S("Device","R_Potentiometer_Trim",rv,"50k (OFFSET)",125,y(145),"Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical","SX-TRIM-002",props={"Manufacturer":"BOCHEN","MPN":"3296W-1-503","Supplier":"LCSC","SupplierPN":"C118911"})
    N("+15V",rv+".1"); N(f"{P}_OFS",rv+".2"); N("-15V",rv+".3")
    R(r(110),"91k","SX-R-121","FLAD",f"{P}_FC",185,y(145))
    u,pins=iv; N(f"{P}_OUTI",f"{u}.{pins[0]}"); N("AGND",f"{u}.{pins[1]}"); N(f"{P}_IV",f"{u}.{pins[2]}")
    R(r(111),"8k2","SX-R-105",f"{P}_OUTI",f"{P}_IV",255,y(45),props={"Note":"Output scale for the hot drive default (decision 219)"})
    C(c(106),"100p C0G","SX-C-008",f"{P}_OUTI",f"{P}_IV",272,y(45))
    CP(c(107),f"{P}_IV",f"{P}_PA_M",286,y(75)); CP(c(109),f"{P}_PA",f"{P}_PA_M",294,y(75))
    R(r(112),"100k","SX-R-007",f"{P}_PA","AGND",300,y(95))
    u,pins=post; N(f"{P}_PA",f"{u}.{pins[0]}"); N(f"{P}_PFB",f"{u}.{pins[1]}"); N(f"{P}_FILT",f"{u}.{pins[2]}")
    R(r(113),"6k2","SX-R-091",f"{P}_PFB",f"{P}_FILT",320,y(50))
    R(r(114),"10k","SX-R-002",f"{P}_PFB",f"{P}_PGN",338,y(50))
    # Q VCA (LM13700 half)
    pplus,pminus,pout,piabc=ota_pins
    S("Amplifier_Operational","LM13700",ota_ref,"LM13700",200,y(140),"Package_SO:SOIC-16_3.9x9.9mm_P1.27mm","SX-IC-006",ota_unit,{"Manufacturer":"Texas Instruments"})
    N(f"{P}_QPLUS",f"{ota_ref}.{pplus}"); N(f"{P}_QSUM",f"{ota_ref}.{pminus}"); N(f"{P}_SINN",f"{ota_ref}.{pout}"); N(f"{P}_IABC",f"{ota_ref}.{piabc}")
    R(r(115),"560","SX-R-094",f"{P}_QPLUS","AGND",215,y(160))
    R(r(116),"560","SX-R-094","AGND",f"{P}_QSUM",232,y(160))
    R(r(117),"18k","SX-R-092",f"{P}_IV",f"{P}_QSUM",240,y(118))
    R(r(118),"51k","SX-R-093",f"{P}_RHALF",f"{P}_FIN",255,y(150),props={"Note":"Half compensation (default)"})
    R(r(119),"18k","SX-R-092",f"{P}_FIN",f"{P}_RFULL",272,y(150),props={"Note":"Full compensation"})
    jq=f"JP{102+o}"
    S("Connector_Generic","Conn_01x03",jq,"Q COMP (1-2 HALF, 2-3 FULL, open NONE)",295,y(135),"Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical","SX-CONN-005")
    N(f"{P}_RHALF",jq+".1"); N(f"{P}_QSUM",jq+".2"); N(f"{P}_RFULL",jq+".3")
    R(r(120),"36k","SX-R-097",f"{P}_IABC","QW",185,y(125),props=PROV)
    R(r(123),"30k","SX-R-050",f"{P}_IABC","QLIM",195,y(125),props=PROV)   # resonance limit (decision 200)
    R(r(121),"100k","SX-R-007",f"{P}_POSTFILT","AGND",395,y(90))
    for k,net in ((101,"SIN"),(102,"IV"),(103,"POSTFILT")):
        S("Connector","TestPoint",f"TP{k+o}",f"{P}_{net}",400,y(100),"TestPoint:TestPoint_Pad_D1.5mm","none (PCB test pad)"); N(f"{P}_{net}",f"TP{k+o}.1")
    # the wet path comes back from the HPF sheet's LPF / HPF select U620 as FSEL (decision 217)
    for (u,unit,pin_in,pin_d,pin_s,src) in (dgA,dgB):
        S("Analog_Switch","DG413xY",u,"DG413DY",370,y(60 if src=='FAC' else 100),"Package_SO:SOIC-16_3.9x9.9mm_P1.27mm","SX-IC-005",unit,{"Manufacturer":"Vishay"})
        N("BYP_A",f"{u}.{pin_in}"); N(f"{P}_POSTFILT",f"{u}.{pin_d}"); N(f"{P}_{src}",f"{u}.{pin_s}")
# L: OTA A = unit 3 (+3,-4,out5,IABC1); R: OTA B = unit 1 (+14,-13,out12,IABC16)
side("L",0,0,"U101",3,"U103",(3,4,5,1),("U104",(2,3,1)),("U105",(2,3,1)),("U106",(3,2,1)),
     ("U108",1,1,2,3,"FAC"),("U91084",4,16,15,14,"FSEL"))
side("R",50,165,"U102",1,"U91031",(14,13,12,16),("U91042",(6,5,7)),("U91052",(6,5,7)),("U91062",(5,6,7)),
     ("U91082",2,8,7,6,"FAC"),("U91083",3,9,10,11,"FSEL"))
ne("U104",1,90,75); ne("U104",2,90,240,"U91042")
ne("U105",1,255,75); ne("U105",2,255,240,"U91052")
ne("U106",1,320,75); ne("U106",2,320,240,"U91062")
# ---------------- shared: cutoff summer (CV chaining, clamp and CV OUT: decision 165)
Y=355
S("Device","R_Potentiometer_MountingPin","RV181","50k lin (CUTOFF)",40,Y+15,"syntsamix:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_MP","SX-POT-003",props={"Manufacturer":"Alpha","MPN":"RD901F-40-15K-B50K","Supplier":"Tayda","SupplierPN":"A-4730","Note":"Panel; clockwise end (pin 3) raises the cutoff"})
N("-15V","RV181.1"); N("CUTW","RV181.2"); N("+15V","RV181.3")
R("R181","100k","SX-R-007","CUTW","CUT_P",62,Y+15)
# +KNOB button (decisions 197, 198): released 2-1 = CV ONLY, pressed 2-3 = CV + POT, LED lit when pressed
S("Switch","SW_Push_DPDT","SW182","+KNOB (latching)",75,Y+15,"syntsamix:SW_Latching_8.5x8.5mm_CW_GPBS850L","SX-SW-001")
N("CV_NORM","SW182.1"); N("CUT_P","SW182.2"); N("CUT_Q","SW182.3"); N("PGND","SW182.5"); N("KNOB_LEDK","SW182.6")
S("Device","LED","D186","+KNOB LED",75,Y+30,"LED_SMD:LED_0805_2012Metric","SX-D-017"); N("KNOB_LEDK","D186.1"); N("KNOB_LED","D186.2")
R("R193","12k","SX-R-008","+15V","KNOB_LED",60,Y+30)
R("R188","200k","SX-R-116","CUT_Q","FSUM",88,Y+15)
# CV AMT attenuator (decision 197): clockwise end on the CV IN tip, wiper into the summer leg
S("Device","R_Potentiometer_MountingPin","RV184","100k lin (CV AMT)",50,Y+40,"syntsamix:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_MP","SX-POT-016")
N("AGND","RV184.1"); N("CVAW","RV184.2"); N("CVIN","RV184.3")
S("Connector_Audio","AudioJack2_SwitchT","J181","CUTOFF CV IN (1 V/oct)",40,Y+45,"Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles","SX-CONN-014")
N("CVIN","J181.T"); N("CV_NORM","J181.TN"); N("AGND","J181.S")
R("R182","100k","SX-R-007","CVAW","FSUM",62,Y+45)
S("Amplifier_Operational","TL072","U107","TL072",100,Y+30,"Package_SO:SOIC-8_3.9x4.9mm_P1.27mm","SX-IC-007",1,NE)
N("FSUM","U107.2"); N("AGND","U107.3"); N("FCV","U107.1")
# summer feedback fixed at 192k; the V/OCT trimmer RV182 is a rheostat in the ladder branch only (decision 230):
# FCV -> RV182 -> FLAD -> R110 / R160. Wiper on pin 1, so clockwise lowers the resistance and raises the scale
R("R183","180k","SX-R-122","FSUM","FSER",90,Y); R("R187","12k","SX-R-008","FSER","FCV",100,Y)
S("Device","R_Potentiometer_Trim","RV182","10k (V/OCT)",112,Y,"Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical","SX-TRIM-003",props={"Manufacturer":"BOCHEN","MPN":"3296W-1-103","Supplier":"LCSC","SupplierPN":"C118954"})
N("FCV","RV182.1"); N("FCV","RV182.2"); N("FLAD","RV182.3")
C("C181","22p C0G","SX-C-004","FSUM","FCV",130,Y)
# FCV clamp: back-to-back zeners, anodes joined (Device:D pin 1 = cathode)
S("Device","D","D184","BZT52C11",115,Y-15,"Diode_SMD:D_SOD-123","SX-D-018"); N("FSUM","D184.1"); N("FZMID","D184.2")
S("Device","D","D185","BZT52C11",130,Y-15,"Diode_SMD:D_SOD-123","SX-D-018"); N("FCV","D185.1"); N("FZMID","D185.2")
# CV OUT: inverting, 53k/100k: 1 V/oct into a 50k input behind R192 (decision 230)
S("Amplifier_Operational","TL072","U91072","TL072",130,Y+40,"Package_SO:SOIC-8_3.9x4.9mm_P1.27mm","SX-IC-007",2,NE)
N("AGND","U91072.5"); N("CVO_N","U91072.6"); N("CVO_A","U91072.7")
R("R189","100k","SX-R-007","FCV","CVO_N",110,Y+40)
R("R190","51k","SX-R-093","CVO_N","CVO_M",130,Y+55); R("R191","2k","SX-R-003","CVO_M","CVO_A",140,Y+55)
R("R192","1k","SX-R-035","CVO_A","CVOUT",150,Y+40)
S("Connector_Audio","AudioJack2_SwitchT","J182","CV OUT (1 V/oct)",165,Y+40,"Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles","SX-CONN-014")
N("CVOUT","J182.T"); N("AGND","J182.S")
# resonance
R("R184","12k","SX-R-008","+15V","QTOP",160,Y+10,props={"Note":"R184 12k keeps RV183 within Alpha's 0.02 W non-B rating (17 mW, was 21 mW at 10k); provisional with R120/R170: set from the SSI2144 breadboard (simulation/filter/BREADBOARD.md)"})
S("Device","R_Potentiometer_MountingPin","RV183","10k rev. audio (RESONANCE)",180,Y+25,"syntsamix:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_MP","SX-POT-012",props={"Manufacturer":"Alpha","MPN":"RD901F-40-15K-C10K","Supplier":"Tayda","SupplierPN":"A-5369","Note":"Reverse-audio (C) taper per SSI2144 datasheet Figure 3"})
N("QBOT","RV183.1"); N("QW","RV183.2"); N("QTOP","RV183.3")
S("Device","D","D181","1N4148W",200,Y+25,"Diode_SMD:D_SOD-123","SX-D-003"); N("QMID","D181.1"); N("QBOT","D181.2")
S("Device","D","D182","1N4148W",228,Y+25,"Diode_SMD:D_SOD-123","SX-D-003"); N("-15V","D182.1"); N("QMID","D182.2")
# resonance limit jumper and L/R link (decision 200)
S("Connector_Generic","Conn_01x02","JP182","RES LIMIT (fitted = full)",180,Y+45,"Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical","SX-CONN-030")
N("QW","JP182.1"); N("QLIM","JP182.2")
R("R194","10k","SX-R-002","L_QSUM","R_QSUM",200,Y+45)
# bypass button
S("Switch","SW_Push_DPDT","SW181","FILTER BYPASS (latching)",260,Y+25,"","SX-SW-001")
N("BYP","SW181.3"); N("+5V_SW","SW181.2"); N("BYP_LEDK","SW181.6"); N("PGND","SW181.5")
S("Device","LED","D183","BYPASS LED",290,Y+25,"LED_SMD:LED_0805_2012Metric","SX-D-017"); N("BYP_LEDK","D183.1"); N("BYP_LED","D183.2")
R("R185","12k","SX-R-008","+15V","BYP_LED",305,Y+25)
R("R186","100k","SX-R-007","PGND","BYP",245,Y+40)
# ESD (decision 210): series resistor into the DG413 logic inputs, TVS on the CV IN tip,
# rail diodes on the jack side of R192 (CV OUT), pot frames to AGND through bridged solder jumpers
R("R195","10k","SX-R-002","BYP","BYP_A",245,Y+50)
TVS={"Manufacturer":"hongjiacheng","MPN":"H24VND3BA","Supplier":"LCSC","SupplierPN":"C20615815"}
S("Device","D_TVS","D187","H24VND3BA",30,Y+45,"Diode_SMD:D_SOD-323","SX-D-019",props=TVS); N("CVIN","D187.1"); N("AGND","D187.2")
S("Device","D","D188","1N4148W",160,Y+30,"Diode_SMD:D_SOD-123","SX-D-003"); N("+15V","D188.1"); N("CVOUT","D188.2")
S("Device","D","D189","1N4148W",160,Y+50,"Diode_SMD:D_SOD-123","SX-D-003"); N("CVOUT","D189.1"); N("-15V","D189.2")
for rv,jp in (("RV181","JP183"),("RV183","JP184"),("RV184","JP185")):
    S("Jumper","SolderJumper_2_Bridged",jp,"FRAME",270,Y+int(jp[-1])*8,"Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm","none (PCB solder jumper)")
    N(f"{rv}_FRAME",f"{rv}.MP",f"{jp}.1"); N("AGND",f"{jp}.2")
for k,net in ((181,"FCV"),(182,"QW"),(183,"AGND")):
    S("Connector","TestPoint",f"TP{k}",net,500,Y+k-180,"TestPoint:TestPoint_Pad_D1.5mm","none (PCB test pad)"); N(net,f"TP{k}.1")
# power units and unused LM13700 parts
S("Amplifier_Operational","LM13700","U91035","LM13700",335,Y+25,"Package_SO:SOIC-16_3.9x9.9mm_P1.27mm","SX-IC-006",5,{"Manufacturer":"Texas Instruments"}); N("-15V","U91035.6"); N("+15V","U91035.11")
S("Amplifier_Operational","LM13700","U91034","LM13700",350,Y+10,"Package_SO:SOIC-16_3.9x9.9mm_P1.27mm","SX-IC-006",4,{"Manufacturer":"Texas Instruments"}); N("AGND","U91034.7")
S("Amplifier_Operational","LM13700","U91032","LM13700",350,Y+40,"Package_SO:SOIC-16_3.9x9.9mm_P1.27mm","SX-IC-006",2,{"Manufacturer":"Texas Instruments"}); N("AGND","U91032.10")
for i,(t,x) in enumerate((("U91043",370),("U91053",382),("U91063",394),("U91073",406))):
    ne(t[:2]+t[3:5] if False else "U10"+t[4],3,x,Y+25,t); N("+15V",t+".8"); N("-15V",t+".4")
S("Analog_Switch","DG413xY","U91085","DG413DY",425,Y+25,"Package_SO:SOIC-16_3.9x9.9mm_P1.27mm","SX-IC-005",5,{"Manufacturer":"Vishay"})
N("-15V","U91085.4"); N("AGND","U91085.5"); N("+5V_SW","U91085.12"); N("+15V","U91085.13")
# decoupling: 100n from each rail per IC
k=191
for i in range(8):
    x=455+i*13
    C(f"C{k}","100n","SX-C-002","+15V","AGND",x,Y+12); k+=1
    C(f"C{k}","100n","SX-C-002","-15V","AGND",x,Y+38); k+=1
C("C207","100n","SX-C-002","+5V_SW","AGND",455+8*13,Y+12)   # U108's logic supply pin 12 (decisions 257, 259)
netl=[]
for n,p in nets.items():
    d={"name":n,"pins":p}
    if n in ("L_PREFILT","R_PREFILT"): d.update(scope="hierarchical",shape="input")
    elif n in ("L_POSTFILT","R_POSTFILT","L_FAC","R_FAC","L_FILT","R_FILT","FCV","QW","QLIM"): d.update(scope="hierarchical",shape="output")
    elif n in ("L_FSEL","R_FSEL"): d.update(scope="hierarchical",shape="input")
    elif n not in ("+15V","-15V","+5V","+5V_SW","AGND","PGND"): d["scope"]="local"
    netl.append(d)
out={"auto_layout":False,"max_paper":"A2","symbols":syms,"nets":netl}
CARD=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')+'/'
os.makedirs(T,exist_ok=True)
json.dump(out,open(T+'filter.json','w'),separators=(',',':'))
json.dump([["kicad_set_project",{"project_dir":CARD.rstrip('/'),"sch_file":CARD+'filter.kicad_sch'}],["sch_build_circuit",out]],open(T+'calls_filter.json','w'))
print(len(syms),"symbols",len(netl),"nets")
# sanity: nets with a single pin
for n,p in nets.items():
    if len(p)<2 and not n.endswith(("_PREFILT","_FSEL")): print("single-pin net",n,p)
