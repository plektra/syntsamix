# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Headphones sheet, drawn with real wires.

Reference netlist: headphones_build.py (check_netlist.py headphones.json).
Left: the main/cue source switch (DG413 on PFL_ACT) and the volume pot block.
Middle: the TPA6120A2 with its input, feedback and output resistors.
Right: the protection relay (drawn rotated, commons on top) and the header J751 for the panel jack.
Bottom: PFL-active LED, supplies and decoupling; bottom right: the beat LED on the cue bus (decision 216).
"""
import json,os
from schlayout import Sheet
R0805="Resistor_SMD:R_0805_2012Metric"; R2512="Resistor_SMD:R_2512_6332Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
SO16="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"; CP="Capacitor_SMD:CP_Elec_5x5.4"
KK3="Connector_Molex:Molex_KK-254_AE-6410-03A_1x03_P2.54mm_Vertical"
VI={"Manufacturer":"Vishay"}
SO8="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
ST072={"Manufacturer":"STMicroelectronics","MPN":"TL072CDT","Supplier":"LCSC","SupplierPN":"C6961"}   # SX-IC-007 fee-free (decision 137)
s=Sheet(); NC=[]
P=lambda pn,**k: {"ProjectPN":pn,**k}
def R(ref,val,pn,x,y,rot=90,fp=R0805,**kw): return s.place("Device","R",ref,val,x,y,rot,fp=fp,props=P(pn,**kw))
def C(ref,val,pn,x,y,rot=0): return s.place("Device","C",ref,val,x,y,rot,fp=C0805,props=P(pn))
def TL(ref,unit,x,y): return s.place("Amplifier_Operational","TL072",ref,"TL072",x,y,0,unit,SO8,P("SX-IC-007",**ST072))
def DG(ref,unit,x,y): return s.place("Analog_Switch","DG413xY",ref,"DG413DY",x,y,0,unit,SO16,P("SX-IC-005",**VI,Assembly="hand (decision 150)",))
gnd=lambda at,rot=0: s.power("GNDA",at,rot)
up=lambda p,d=2.54:(p[0],p[1]-d); dn=lambda p,d=2.54:(p[0],p[1]+d); lt=lambda p,d=2.54:(p[0]-d,p[1]); rt=lambda p,d=2.54:(p[0]+d,p[1])
def lab(at,name,rot=0): s.label(name,at,rot)
def hier(at,name,rot,shape): s.label(name,at,rot,"hierarchical",shape)
def ctrl(p): q=dn(p,2.54); s.wire(p,q,rt(q,5.08)); lab(rt(q,5.08),"PFL_S",0)

# ======================================================================== source switch: main while PFL_ACT is high, cue while it is low
for side,ymain,ycue,(um,umu,pm_in,pm_out,pm_c),(uc,ucu,pc_in,pc_out,pc_c),tp in (
        ("L",45.72,66.04,("U751",1,2,3,1),("U97513",3,10,11,9),"TP751"),
        ("R",111.76,132.08,("U97512",2,6,7,8),("U97514",4,15,14,16),"TP752")):
    hier((25.4,ymain),f"MAIN_{side}_OUT",180,"input"); hier((25.4,ycue),f"CUE_{side}_SUM",180,"input")
    a=DG(um,umu,55.88,ymain); s.wire((25.4,ymain),a(pm_in)); ctrl(a(pm_c))
    b=DG(uc,ucu,55.88,ycue); s.wire((25.4,ycue),b(pc_in)); ctrl(b(pc_c))
    sel=(76.2,ymain); s.wire(a(pm_out),sel); s.wire(b(pc_out),(sel[0],ycue),sel)
    s.wire(sel,(88.9,ymain)); lab((88.9,ymain),f"HP_{side}_SEL",0); s.tp(tp,f"HP_{side}_SEL",(sel[0],ymain+10.16),"right")
hier((25.4,160.02),"PFL_ACT",180,"input"); s.wire((25.4,160.02),(33.02,160.02)); lab((33.02,160.02),"PFL_ACT",0)
# U751's control pins behind 10k at the pin (decision 210: CMOS inputs fed from the chain logic line)
rs=R("R775","10k","SX-R-002",48.26,160.02,Note="ESD series resistor at U751's IN pins, place at the pins (decision 210)")
s.wire((33.02,160.02),rs(1)); s.wire(rs(2),rt(rs(2),5.08)); lab(rt(rs(2),5.08),"PFL_S",0)
# volume pot block (dual 10k log): CCW = off
pt=s.place("Device","R_Potentiometer_Dual_MountingPin","RV751","PHONES 10k A dual",111.76,91.44,0,fp="syntsamix:Potentiometer_Alpha_RD902F-40-00D_Dual_Vertical_MP",
           props=P("SX-POT-005",Manufacturer="Alpha",Note="Panel PHONES level; pin 3/6 = clockwise end"))
s.wire(pt(1),lt(pt(1),2.54),dn(lt(pt(1),2.54),2.54)); gnd(dn(lt(pt(1),2.54),2.54))
s.wire(pt(4),dn(pt(4),5.08)); gnd(dn(pt(4),5.08))
s.wire(pt(3),dn(pt(3),10.16)); lab(dn(pt(3),10.16),"HP_L_SEL",270)
s.wire(pt(6),rt(pt(6),5.08)); lab(rt(pt(6),5.08),"HP_R_SEL",0)
s.wire(pt(2),up(pt(2),7.62)); lab(up(pt(2),7.62),"HP_L_W",90)
s.wire(pt(5),up(pt(5),7.62)); lab(up(pt(5),7.62),"HP_R_W",90)
# pot frame (MP) to AGND through bridged solder jumper, cut for a metal panel (decision 210)
yf=pt("MP")[1]+17.78; s.wire(pt("MP"),(pt("MP")[0],yf),(pt("MP")[0]+10.16,yf))
jf=s.place("Jumper","SolderJumper_2_Bridged","JP751","FRAME",pt("MP")[0]+15.24,yf,0,fp="Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm",props=P("none (PCB solder jumper)",Note="RV751 frame to AGND (decision 210)"))
s.wire(jf(2),dn(jf(2),2.54)); gnd(dn(jf(2),2.54))

# ======================================================================== TPA6120A2: non-inverting gain 2 per side (TI SLOS431B Figure 14)
XT,YT=182.88,88.9
u=s.place("syntsamix","TPA6120A2","U752","TPA6120A2DWP",XT,YT,0,
          fp="Package_SO:SO-20-1EP_7.52x12.825mm_P1.27mm_EP6.045x12.09mm_Mask3.56x4.47mm_ThermalVias",
          props=P("SX-IC-015",Manufacturer="Texas Instruments",MPN="TPA6120A2DWPR",Supplier="LCSC",SupplierPN="C70439",Note="Thermal pad to AGND copper with vias (SLOS431B)"))
for pin,net in (("3","+15V"),("18","+15V")): s.wire(u(pin),up(u(pin),5.08)); s.power(net,up(u(pin),5.08))
for pin in ("1","20"): s.wire(u(pin),dn(u(pin),5.08)); s.power("-15V",dn(u(pin),5.08))
s.wire(u("21"),dn(u("21"),5.08)); gnd(dn(u("21"),5.08))
XO=205.74
for side,pin_p,pin_n,pin_o,rs,ri,rf,ro,yfb,sgn in (("L","4","5","2","R751","R752","R753","R754",58.42,-1),("R","17","16","19","R755","R756","R757","R758",119.38,1)):
    yp=u(pin_p)[1]
    s.wire((139.7,yp),(144.78,yp)); lab((139.7,yp),f"HP_{side}_W",180)
    r=R(rs,"51","SX-R-081",152.4,yp); s.wire((144.78,yp),r(1)); s.wire(r(2),u(pin_p))
    n=(165.1,u(pin_n)[1]); s.wire(u(pin_n),n,(n[0],yfb))
    f=R(rf,"1k","SX-R-035",XT,yfb); s.wire((n[0],yfb),f(1)); s.wire(f(2),(XO,yfb))
    o=(XO,u(pin_o)[1]); s.wire(u(pin_o),o); s.wire((XO,yfb),o)
    yi=n[1]+sgn*10.16; ri_=R(ri,"1k","SX-R-035",157.48,yi,270); s.wire((n[0],yi),ri_(1)); s.wire(ri_(2),lt(ri_(2),2.54)); gnd(lt(ri_(2),2.54),270)
    rr=R(ro,"39R2","SX-R-082",XO+10.16,o[1],fp=R2512,Note="2512 (1 W): full-level output into 32 ohm"); s.wire(o,rr(1))
    if side=="L": rol=rr(2)
    else: ror=rr(2)

# ======================================================================== relay and jack
Xr,Yr=264.16,68.58
k=s.place("Relay","G6K-2","K751","G6K-2F-Y DC12",Xr,Yr,180,fp="Relay_SMD:Relay_DPDT_Omron_G6K-2F-Y",
          props=P("SX-K-001",Manufacturer="Omron",MPN="G6K-2F-Y DC12",Supplier="LCSC",SupplierPN="C397194",Note="Pole 2 (6/7/5) left, pole 1 (3/2/4) right; released = jack to AGND through 1k"))
s.wire(rol,(k("5")[0],rol[1]),k("5"))
yro=Yr+45.72; s.wire(ror,(226.06,ror[1]),(226.06,yro),(k("4")[0],yro),k("4"))
for pin,ref in (("7","R759"),("2","R760")):
    r=R(ref,"1k","SX-R-035",k(pin)[0],k(pin)[1]+3.81,0); s.wire(k(pin),r(1)); s.wire(r(2),dn(r(2),1.27)); gnd(dn(r(2),1.27))
kp=(k("1")[0],k("1")[1]+2.54); s.wire(k("1"),kp)
d=s.place("Device","D","D751","1N4148W",kp[0]+6.35,kp[1],0,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003")); s.wire(kp,d(1)); s.wire(d(2),(kp[0]+12.7,kp[1]))
xn=kp[0]+12.7; s.wire((xn,kp[1]),(xn,k("8")[1]-2.54),(k("8")[0],k("8")[1]-2.54),k("8"))
s.wire((xn,k("8")[1]-2.54),(xn+7.62,k("8")[1]-2.54)); hier((xn+7.62,k("8")[1]-2.54),"RLY_N",0,"input")
r=R("R761","330","SX-R-066",kp[0],kp[1]+7.62,0); s.wire(kp,r(1)); s.wire(r(2),dn(r(2),5.08)); s.power("+15V",dn(r(2),5.08),180)
# J751: header for the panel-mounted PHONES jack (Rean NYS230, SX-CONN-019, decision 162): 1 = tip (left), 2 = ring (right), 3 = sleeve (AGND).
# Drawn above and right of the relay, pins facing left.
j=s.place("Connector_Generic","Conn_01x03","J751","PHONES JACK",Xr+25.4,Yr-30.48,0,fp=KK3,
          props=P("SX-CONN-020",Manufacturer="Molex",MPN="22-27-2031",Supplier="Mouser",SupplierPN="538-22-27-2031",Note="KK 254 header for the twisted cable to the panel jack J751 (NYS230): 1 T, 2 R, 3 S"))
# label points on the jack lines' vertical runs (their clamps are drawn to the right, placed at J751)
ym=j("2")[1]+12.7; s.wire(j("2"),(k("3")[0],j("2")[1]),(k("3")[0],ym)); s.wire((k("3")[0],ym),k("3")); lab((k("3")[0],ym),"HP_R",0)
s.wire(j("1"),(k("6")[0],j("1")[1]),(k("6")[0],ym)); s.wire((k("6")[0],ym),k("6")); lab((k("6")[0],ym),"HP_L",180)
# J751 clamps (decision 210): 1N4148W to +-15 V on the jack side of the 39R2 and the relay, at J751
for net,dpr,dmr,yo in (("HP_L","D756","D757",Yr+5.08),("HP_R","D758","D759",Yr+25.4)):
    x0=Xr+45.72; xc=x0+7.62; xm=xc+12.7; lab((x0,yo),net,180)
    dp=s.place("Device","D",dpr,"1N4148W",xc-3.81,yo-7.62,0,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003",Note="ESD clamp to +15 V at J751 (decision 210)"))
    s.wire((xc,yo),dp(2)); s.wire(dp(1),lt(dp(1),2.54),up(lt(dp(1),2.54),2.54)); s.power("+15V",up(lt(dp(1),2.54),2.54))
    dm=s.place("Device","D",dmr,"1N4148W",xm+3.81,yo-7.62,0,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003",Note="ESD clamp to -15 V at J751 (decision 210)"))
    s.wire((xm,yo),dm(1)); s.wire(dm(2),rt(dm(2),2.54),up(rt(dm(2),2.54),2.54)); s.power("-15V",up(rt(dm(2),2.54),2.54))
    s.wire((x0,yo),(xc,yo)); s.wire((xc,yo),(xm,yo))
s.wire(j("3"),lt(j("3"),2.54),dn(lt(j("3"),2.54),5.08)); gnd(dn(lt(j("3"),2.54),5.08))

# ======================================================================== PFL-active LED, supplies and decoupling
led=s.place("Device","LED","D752","PFL yellow",60.96,182.88,0,fp="LED_SMD:LED_0805_2012Metric",
            props=P("SX-D-016",Manufacturer="Hubei KENTO",MPN="KT-0805Y",Supplier="LCSC",SupplierPN="C2296",Note="PFL active: lights while PFL_ACT is low; 0805 under a printed bezel window"))
s.wire(led(1),lt(led(1),7.62)); lab(lt(led(1),7.62),"PFL_ACT",180)
r=R("R762","1k5","SX-R-044",led(2)[0]+10.16,led(2)[1],270); s.wire(led(2),r(2)); s.wire(r(1),rt(r(1),2.54)); s.power("+5V",rt(r(1),2.54),270)
Y2=213.36; x=50.8
p=DG("U97515",5,x,Y2)
s.wire(p(13),up(p(13),5.08)); s.power("+15V",up(p(13),5.08)); s.wire(p(12),up(p(12),2.54),rt(up(p(12),2.54),5.08)); s.power("+5V",rt(up(p(12),2.54),5.08))
s.wire(p(5),dn(p(5),5.08)); gnd(dn(p(5),5.08)); s.wire(p(4),dn(p(4),2.54),rt(dn(p(4),2.54),5.08)); s.power("-15V",rt(dn(p(4),2.54),5.08))
x=91.44
for ref,net in (("C751","+15V"),("C752","+15V"),("C757","+15V")):
    c=C(ref,"100n","SX-C-002",x,Y2-7.62); s.power(net,c(1)); gnd(c(2)); x+=12.7
x=91.44
for ref in ("C753","C754","C758"):
    c=C(ref,"100n","SX-C-002",x,Y2+17.78); s.wire(c(1),up(c(1),2.54)); s.power("-15V",up(c(1),2.54),180); gnd(c(2)); x+=12.7
c=s.place("Device","C_Polarized","C755","10u 35V",x+5.08,Y2-7.62,0,fp=CP,props=P("SX-C-024",Manufacturer="ROQANG",MPN="RVT1V100M0505",Supplier="LCSC",SupplierPN="C72486",Note="TPA6120A2 bulk decoupling")); s.power("+15V",c(1)); gnd(c(2))
c=s.place("Device","C_Polarized","C756","10u 35V",x+5.08,Y2+17.78,0,fp=CP,props=P("SX-C-024",Manufacturer="ROQANG",MPN="RVT1V100M0505",Supplier="LCSC",SupplierPN="C72486",Note="TPA6120A2 bulk decoupling")); s.wire(c(1),up(c(1),5.08)); gnd(up(c(1),5.08),180)
s.wire(c(2),dn(c(2),5.08)); s.power("-15V",dn(c(2),5.08))
c=C("C766","100n","SX-C-002",152.4,Y2-7.62); s.power("+5V",c(1)); gnd(c(2))   # DG413 logic supply pin 12 (decision 260)

# ======================================================================== beat LED on the cue bus (decision 216; simulation/beat)
# U753A: inverting half-wave rectifier summing both cue sides, averaging feedback; envelope negative-going on BT_RECT
YB=190.5; XS=185.42; XR=222.25
def Ch(ref,val,pn,x,y): return s.place("Device","C",ref,val,x,y,90,fp=C0805,props=P(pn))
def D48(ref,x,y): return s.place("Device","D",ref,"1N4148W",x,y,0,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003"))
def NPN(ref,x,y,note): return s.place("Transistor_BJT","Q_NPN_BEC",ref,"MMBT3904",x,y,0,fp="Package_TO_SOT_SMD:SOT-23",props=P("SX-Q-001",Manufacturer="onsemi",MPN="MMBT3904LT1G",Note=note))
ra=R("R763","22k","SX-R-047",170.18,YB); rb=R("R764","22k","SX-R-047",170.18,YB+10.16)
s.wire(lt(ra(1),5.08),ra(1)); lab(lt(ra(1),5.08),"CUE_L_SUM",180); s.wire(lt(rb(1),5.08),rb(1)); lab(lt(rb(1),5.08),"CUE_R_SUM",180)
ua=TL("U753",1,198.12,YB-2.54)
s.wire(ra(2),(180.34,YB)); s.wire(rb(2),(180.34,YB+10.16),(180.34,YB)); s.wire((180.34,YB),(XS,YB)); s.wire((XS,YB),ua(2))
s.wire(ua(3),lt(ua(3)),up(lt(ua(3)))); gnd(up(lt(ua(3))),180)
o1=(207.01,ua(1)[1]); s.wire(ua(1),o1)
d1=D48("D753",213.36,o1[1]); s.wire(o1,d1(1)); s.wire(d1(2),(XR,o1[1]))
d2=D48("D754",198.12,YB-15.24); s.wire((XS,YB),(XS,YB-15.24)); s.wire((XS,YB-15.24),d2(1)); s.wire(d2(2),(o1[0],YB-15.24),o1)
rf=R("R765","47k","SX-R-032",203.2,YB-25.4); s.wire((XS,YB-15.24),(XS,YB-25.4)); s.wire((XS,YB-25.4),rf(1)); s.wire(rf(2),(XR,YB-25.4)); s.wire((XR,YB-25.4),(XR,o1[1]))
cf=Ch("C759","1u","SX-C-010",203.2,YB-35.56); s.wire((XS,YB-25.4),(XS,YB-35.56),cf(1)); s.wire(cf(2),(XR,YB-35.56),(XR,YB-25.4))
s.tp("TP753","BEAT_RECT",(XR,o1[1]),"down",7.62)
# two passive low-pass sections, then the DC block
YE=o1[1]
r=R("R766","47k","SX-R-032",231.14,YE); s.wire((XR,YE),r(1)); na=(240.03,YE); s.wire(r(2),na)
c=C("C760","1u","SX-C-010",na[0],YE+7.62); s.wire(na,c(1)); gnd(c(2))
r=R("R767","220k","SX-R-103",248.92,YE); s.wire(na,r(1)); nb=(257.81,YE); s.wire(r(2),nb)
c=C("C761","220n","SX-C-014",nb[0],YE+7.62); s.wire(nb,c(1)); gnd(c(2))
c=Ch("C762","1u","SX-C-010",266.7,YE); s.wire(nb,c(1)); nbp=(275.59,YE); s.wire(c(2),nbp)
r=R("R768","1M","SX-R-060",nbp[0],YE+7.62,0); s.wire(nbp,r(1)); gnd(r(2))
# U753B: comparator, hysteresis on the + input
ub=TL("U97532",2,290.83,YE-2.54); s.wire(nbp,ub(6))
nh=(279.4,YE-17.78); s.wire(ub(5),(nh[0],ub(5)[1]),nh)
r=R("R769","100k","SX-R-007",290.83,nh[1]); s.wire(nh,r(1)); nc=(303.53,ub(7)[1]); s.wire(r(2),(nc[0],nh[1]),nc); s.wire(ub(7),nc)
r=R("R770","220","SX-R-106",270.51,nh[1],270); s.wire(nh,r(1)); s.wire(r(2),lt(r(2),2.54)); gnd(lt(r(2),2.54),270)
# LED driver: Q751 switches the LED to PGND, C763 slows its edges, Q752 holds it off while PFL_ACT is high
YQ=nc[1]
r=R("R771","100k","SX-R-007",312.42,YQ); s.wire(nc,r(1)); nq=(318.77,YQ); s.wire(r(2),nq); nb2=(326.39,YQ); s.wire(nq,nb2)
q=NPN("Q751",334.01,YQ,"Beat LED switch"); s.wire(nb2,q(1)); s.wire(q(2),dn(q(2),2.54)); s.power("GNDPWR",dn(q(2),2.54))
r=R("R772","22k","SX-R-047",nb2[0],YQ+7.62,0); s.wire(nb2,r(1)); s.wire(r(2),dn(r(2),2.54)); s.power("GNDPWR",dn(r(2),2.54))
c=Ch("C763","100n","SX-C-002",331.47,YQ-10.16); s.wire(nb2,(nb2[0],YQ-10.16),c(1)); nk=(q(3)[0],YQ-10.16); s.wire(c(2),nk); s.wire(q(3),nk)
led=s.place("Device","LED","D755","TUNE green",340.36,YQ-15.24,0,fp="LED_SMD:LED_0805_2012Metric",
            props=P("SX-D-011",Manufacturer="Hubei KENTO",MPN="KT-0805G",Supplier="LCSC",SupplierPN="C2297",Note="Beat LED beside the PFL light (decision 216): blinks at the beat rate of the summed cue while PFL_ACT is low; 0805 under a printed bezel window"))
s.wire(nk,(nk[0],YQ-15.24)); r=R("R773","1k","SX-R-035",led(2)[0]+7.62,led(2)[1],270); s.wire(led(2),r(2)); s.wire(r(1),rt(r(1),2.54)); s.power("+5V",rt(r(1),2.54),270)
q2=NPN("Q752",316.23,YQ+20.32,"Beat LED enable: on (LED off) while PFL_ACT is high"); s.wire(nq,(nq[0],q2(3)[1])); s.wire(q2(2),dn(q2(2),2.54)); s.power("GNDPWR",dn(q2(2),2.54))
r=R("R774","100k","SX-R-007",303.53,q2(1)[1]); s.wire(r(2),q2(1)); s.wire(lt(r(1),5.08),r(1)); lab(lt(r(1),5.08),"PFL_ACT",180)
# U753 supply and decoupling
Y3=241.3
p=TL("U97533",3,165.1,Y3+2.54)
s.wire(p(8),up(p(8),5.08)); s.power("+15V",up(p(8),5.08)); s.wire(p(4),dn(p(4),5.08)); s.power("-15V",dn(p(4),5.08))
c=C("C764","100n","SX-C-002",180.34,Y3-7.62); s.power("+15V",c(1)); gnd(c(2))
c=C("C765","100n","SX-C-002",180.34,Y3+17.78); s.wire(c(1),up(c(1),2.54)); s.power("-15V",up(c(1),2.54),180); gnd(c(2))

HERE=os.path.dirname(os.path.abspath(__file__)); CARD=os.path.dirname(HERE)+'/'
T=os.path.join(HERE,'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump([["kicad_set_project",{"project_dir":CARD.rstrip('/'),"sch_file":CARD+'headphones.kicad_sch'}],["sch_build_circuit",s.build_args()]],open(T+'calls_headphones_wired.json','w'))
json.dump({"no_connect":NC},open(T+'headphones_wired_extra.json','w'))
print(len(s.symbols),"symbols",len(s.wires),"wires",len(s.labels),"labels",len(s.powers),"power symbols")
