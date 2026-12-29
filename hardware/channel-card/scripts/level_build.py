# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
import json,os
CARD=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
R0805="Resistor_SMD:R_0805_2012Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
SO8="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"; SO16="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"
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
def CP(ref,a,b,x,y):   # SX-C-032 back to back (decisions 161, 249): a on pin 1 (+), b on pin 2 (−, the shared middle)
    S("Device","C_Polarized",ref,"47u 35V",x,y,"Capacitor_SMD:CP_Elec_5x5.4","SX-C-032",props={"Manufacturer":"ROQANG","MPN":"RVE1V470M0505","Supplier":"LCSC","SupplierPN":"C41435082"}); N(a,ref+".1"); N(b,ref+".2")
SYM={"OPA2171":"Opamp_Dual"}   # no OPA2171 symbol in the KiCad library; Opamp_Dual has the same pinout
MPN={"OPA2171":{"MPN":"OPA2171AIDR"}}
def OA(part,ref,unit,x,y,pins,pn):
    S("Amplifier_Operational",SYM.get(part,part),ref,part,x,y,SO8,pn,unit,{"Manufacturer":"Texas Instruments",**MPN.get(part,{})})
    for net,p in pins: N(net,f"{ref}.{p}")
# ---- audio, one row per side
def side(P,o,y,iv,inv):
    r=lambda n:f"R{n+o}"; c=lambda n:f"C{n+o+20}"
    CP(c(201),f"{P}_POSTFILT",f"{P}_VIN_M",36,y); CP(c(215),f"{P}_VIN",f"{P}_VIN_M",44,y)
    R(r(201),"10k","SX-R-002",f"{P}_VIN",f"{P}_IIN",65,y)
    a,b=(f"{P}_RC",f"{P}_IIN") if P=="L" else (f"{P}_IIN",f"{P}_RC")   # pin order matches the wired drawing
    R(r(202),"100","SX-R-001",a,b,90,y+20)
    C(c(202),"2n2 C0G","SX-C-009",*(("AGND",f"{P}_RC") if P=="L" else (f"{P}_RC","AGND")),115,y+20)
    OA("NE5532",iv[0],iv[1],185,y,((f"{P}_IOUT",iv[2][0]),("AGND",iv[2][1]),(f"{P}_VO",iv[2][2])),"SX-IC-004")
    R(r(203),"10k","SX-R-002",f"{P}_IOUT",f"{P}_VO",175,y-25)
    C(c(203),"100p C0G","SX-C-008",f"{P}_IOUT",f"{P}_VO",205,y-25)
    R(r(204),"10k","SX-R-002",f"{P}_VO",f"{P}_INV",225,y)
    OA("NE5532",inv[0],inv[1],260,y,((f"{P}_INV",inv[2][0]),("AGND",inv[2][1]),(f"{P}_POSTFADE",inv[2][2])),"SX-IC-004")
    R(r(205),"10k","SX-R-002",f"{P}_INV",f"{P}_POSTFADE",255,y-25)
side("L",0,70,("U202",1,(2,3,1)),("U203",1,(2,3,1)))
side("R",50,160,("U92022",2,(6,5,7)),("U92032",2,(6,5,7)))
S("syntsamix","SSI2162","U201","SSI2162",145,115,"Package_SO:SSOP-10_3.9x4.9mm_P1.00mm","SX-IC-002",props={"Assembly":"hand (decision 155)","Manufacturer":"Sound Semiconductor","MPN":"SSI2162SS-TU","Supplier":"Electrokit"})
for pn,net in ((2,"L_IIN"),(3,"VC_L"),(4,"L_IOUT"),(1,"MODE"),(9,"R_IIN"),(8,"VC_R"),(7,"R_IOUT")): N(net,f"U201.{pn}")
N("+15V","U201.10"); N("-15V","U201.6"); N("AGND","U201.5")
R("R206","14k3","SX-R-030","+15V","MODE",120,125,props={"Note":"DNP = Class AB (default); fit for Class A, mode current about 1 mA (datasheet Rev 1.2)"})
# ---- fader law (shared)
Y=250
S("Device","R_Potentiometer_MountingPin","RV201","10k lin FADER",40,Y,"Potentiometer_THT:Potentiometer_Bourns_PTA6043_Single_Slide","SX-POT-019",props={"Manufacturer":"Same Sky","MPN":"PTNS2-6015M-B10","Supplier":"Mouser","SupplierPN":"179-PTNS2-6015M-B10","Note":"Pin 1 = bottom of travel (datasheet: output rises from terminal 1). Prototype part, 10,000 cycles: a longer-life fader on the same holes for the product (decisions 252, 253)"})
N("-15V","RV201.1"); N("FADW","RV201.2"); N("AGND","RV201.3")
# fader frame (MP tabs) to AGND through bridged solder jumper JP201 (decision 210)
S("Jumper","SolderJumper_2_Bridged","JP201","FRAME",30,Y+15,"Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm","none (PCB solder jumper)")
N("RV201_FRAME","RV201.MP","JP201.1"); N("AGND","JP201.2")
# U204 = OPA2171: input range includes V- (the wiper reaches -15 V), no phase reversal (TI SBOS516H).
# Its inputs have back-to-back diodes, so the superdiodes (open loop when off) stay on the TL072 (U205)
OA("OPA2171","U204",1,70,Y,(("FADW",3),("VB",2),("VB",1)),"SX-IC-021")
R("R207","100k","SX-R-007","VB","RA_MID",205,Y-30); R("R223","13k","SX-R-011","RA_MID","VSUM",225,Y-30)
R("R208","300k","SX-R-096","+15V","RC_MID",240,Y-40); R("R224","150k","SX-R-098","RC_MID","VSUM",255,Y-40)
R("R209","100k","SX-R-007","VB","SD1IN",100,Y+5)
R("R210","220k","SX-R-103","+15V","SD1IN",100,Y+35)
OA("TL072","U92052",2,135,Y+15,(("SD1IN",5),("SD1K",6),("SD1O",7)),"SX-IC-007")
S("Device","D","D201","1N4148W",160,Y+40,"Diode_SMD:D_SOD-123","SX-D-003"); N("SD1O","D201.1"); N("SD1K","D201.2")
R("R211","62k","SX-R-102","SD1K","VSUM",185,Y+15)
R("R212","100k","SX-R-007","VB","SD2IN",100,Y+65)
R("R213","100k","SX-R-007","RQ2_MID","SD2IN",100,Y+95); R("R225","24k","SX-R-031","+15V","RQ2_MID",100,Y+85)
OA("TL072","U205",1,135,Y+75,(("SD2IN",3),("SD2K",2),("SD2O",1)),"SX-IC-007")
S("Device","D","D202","1N4148W",160,Y+100,"Diode_SMD:D_SOD-123","SX-D-003"); N("SD2O","D202.1"); N("SD2K","D202.2")
R("R214","9k1","SX-R-095","SD2K","VSUM",185,Y+75)
OA("OPA2171","U92042",2,250,Y+20,(("AGND",5),("VSUM",6),("VC",7)),"SX-IC-021")
R("R215","10k","SX-R-002","VSUM","VC",265,Y-30)
C("C224","1u","SX-C-010","VSUM","VC",290,Y-30,props={"Note":"10 ms control smoothing: fader wiper noise and click-free mute ramp"})
R("R216","33k","SX-R-006","MUTE_V","VSUM",215,Y+60)
R("R217","30k","SX-R-050","DUCK_V","VSUM",240,Y+60,props={"Note":"SC_ENV into the virtual earth: 0.333 V/V, 10 dB of ducking per -1 V (decisions 97, 153)"})
# ---- BALANCE (decision 227, simulation/level/balance.py): DC only. Clockwise (pin 3) gives BAL_P > 0 and cuts the left side
S("Device","R_Potentiometer_MountingPin","RV202","100k lin (BALANCE)",330,150,"syntsamix:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_MP","SX-POT-018",props={"Manufacturer":"Alpha","Supplier":"Thonk","SupplierPN":"POT_SPECIAL__T18-SHAFT__CENTRE-DET_B100K"})
N("BAL_LO","RV202.1"); N("BALW","RV202.2"); N("BAL_HI","RV202.3")
S("Jumper","SolderJumper_2_Bridged","JP202","FRAME",330,195,"Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm","none (PCB solder jumper)")
N("RV202_FRAME","RV202.MP","JP202.1"); N("AGND","JP202.2")
R("R226","22k","SX-R-047","BAL_HI","+15V",330,172); R("R227","13k","SX-R-011","BAL_HI","AGND",343,165)
R("R228","22k","SX-R-047","-15V","BAL_LO",330,132); R("R229","13k","SX-R-011","BAL_LO","AGND",343,140)
R("R230","5k6","SX-R-119","BALW","AGND",358,160); R("R231","47k","SX-R-032","BALW","BALT",366,152)
C("C236","220n","SX-C-014","BALT","AGND",373,160)
OA("TL072","U206",1,396,155,(("BALT",3),("BALFB",2),("BAL_P",1)),"SX-IC-007")
R("R232","36k","SX-R-097","BALFB","BAL_P",396,170); R("R233","10k","SX-R-002","BALFB","AGND",386,178)
OA("TL072","U92062",2,396,208,(("AGND",5),("BALINV",6),("BAL_N",7)),"SX-IC-007")
R("R234","33k","SX-R-006","BAL_P","BALINV",373,211); R("R235","33k","SX-R-006","BALINV","BAL_N",396,223)
for P_,src,o,d,opa,unit,(pp,pm,po),y in (("L","BAL_P",0,"D205","U207",1,(3,2,1),150),("R","BAL_N",50,"D206","U92072",2,(5,6,7),213)):
    r=lambda n:f"R{n+o}"
    S("Device","D",d,"1N4148W",452,y,"Diode_SMD:D_SOD-123","SX-D-003"); N(src,d+".2"); N(f"BK_{P_}",d+".1")
    R(r(236),"3k3","SX-R-123",f"BK_{P_}","AGND",462,y+8); R(r(237),"24k","SX-R-031",f"BK_{P_}",f"BS_{P_}",472,y)
    R(r(238),"10k","SX-R-002","VC",f"BS_{P_}",472,y-15)
    OA("OPA2171",opa,unit,500,y+3,((f"BS_{P_}",pp),(f"BF_{P_}",pm),(f"VC_{P_}",po)),"SX-IC-021")
    R(r(239),"10k","SX-R-002",f"BF_{P_}",f"VC_{P_}",500,y+18)
    R(r(240),"24k","SX-R-031",f"BF_{P_}",f"BG_{P_}",490,y+25); R(r(241),"3k3","SX-R-123",f"BG_{P_}","AGND",490,y+36)
# buttons
# decision 142: pole 1 switches the control voltage itself (pressed 2-3: source into R216/R217); pin 1 open and a 100k holds the
# resistor end at AGND when released, so no contact sequence can short the source to ground
def button(n,ref,sw,led,rl,rp,x,y,name,src):
    S("Switch","SW_Push_DPDT",sw,f"{name} (latching)",x,y,"","SX-SW-001")
    N(f"{n}_V",sw+".2"); N(src,sw+".3"); N(f"{n}_LEDK",sw+".6"); N("PGND",sw+".5")
    S("Device","LED",led,f"{name} LED",x+30,y,"LED_SMD:LED_0805_2012Metric",{"MUTE":"SX-D-015","DUCK":"SX-D-011"}[name]); N(f"{n}_LEDK",led+".1"); N(f"{n}_LED",led+".2")
    R(rl,"12k","SX-R-008","+15V",f"{n}_LED",x+55,y)
    R(rp,"100k","SX-R-007","AGND",f"{n}_V",x-25,y-15)
button("MUTE","",  "SW201","D203","R219","R220",60,375,"MUTE","-15V")
button("DUCK","",  "SW202","D204","R221","R222",175,375,"DUCK","SC_ENV")
# power units
for t,part,pn,x in (("U92023","NE5532","SX-IC-004",380),("U92033","NE5532","SX-IC-004",395),("U92043","OPA2171","SX-IC-021",410),("U92053","TL072","SX-IC-007",425),("U92063","TL072","SX-IC-007",440),("U92073","OPA2171","SX-IC-021",455)):
    S("Amplifier_Operational",SYM.get(part,part),t,part,x,375,SO8,pn,3,{"Manufacturer":"Texas Instruments",**MPN.get(part,{})}); N("+15V",t+".8"); N("-15V",t+".4")
for i,k in enumerate((225,227,229,231,233,237,239)):   # C235, C236 are used above
    x=330+i*14
    C(f"C{k}","100n","SX-C-002","+15V","AGND",x,140)
    C(f"C{k+1}","100n","SX-C-002","-15V","AGND",x,170)
for k,net in ((201,"VC"),(202,"VB"),(203,"L_POSTFADE"),(204,"R_POSTFADE"),(205,"SC_ENV"),(206,"VC_L"),(207,"VC_R")):
    S("Connector","TestPoint",f"TP{k}",net,500,k,"TestPoint:TestPoint_Pad_D1.5mm","none (PCB test pad)"); N(net,f"TP{k}.1")
netl=[]
for n,p in nets.items():
    d={"name":n,"pins":p}
    if n in ("L_POSTFILT","R_POSTFILT","SC_ENV"): d.update(scope="hierarchical",shape="input")
    elif n in ("L_POSTFADE","R_POSTFADE"): d.update(scope="hierarchical",shape="output")
    elif n not in ("+15V","-15V","+5V","AGND","PGND"): d["scope"]="local"
    netl.append(d)
out={"auto_layout":False,"max_paper":"A2","symbols":syms,"nets":netl}
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')+'/'
os.makedirs(T,exist_ok=True)
json.dump(out,open(T+'level.json','w'),separators=(',',':'))
json.dump([["kicad_set_project",{"project_dir":CARD.rstrip('/'),"sch_file":CARD+'level.kicad_sch'}],["sch_build_circuit",out]],open(T+'calls_level.json','w'))
print(len(syms),"symbols",len(netl),"nets")
for n,p in nets.items():
    if len(p)<2: print("single-pin net",n,p)
