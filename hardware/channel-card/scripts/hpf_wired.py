# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""HPF sheet, drawn with real wires (decisions 217, 220; circuit and values [proposed] until breadboard test 15).

Same parts, references and connections as hpf_build.py, which stays the reference netlist
(check_netlist.py hpf.json). Per side (L top, R middle), left to right: summer with the inverter
below it, integrator 1's input network with the limiter below, integrator 1, the side's SSI2162
(integrator 2 and damping cells) with integrator 2, then the output coupling pair and the LPF / HPF
select switch. The bottom band holds U611 (both sides' integrator 1 cells), the cutoff control
divider, the damping control mix, the HPF button and the supplies.

Unfitted positions (DNP) so the integrator capacitor value can change without a redraw: a resistor
across each integrator capacitor (R610, R616, R640, R646) and a control offset (R663).
"""
import json,os
from schlayout import Sheet
R0805="Resistor_SMD:R_0805_2012Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
SO8="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"; SO16="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"; SSOP10="Package_SO:SSOP-10_3.9x4.9mm_P1.00mm"
CP10="Capacitor_SMD:CP_Elec_5x5.4"
B2B={"Manufacturer":"ROQANG","MPN":"RVT1V100M0505","Supplier":"LCSC","SupplierPN":"C72486"}   # SX-C-024
VI={"Manufacturer":"Vishay"}
ST={"Manufacturer":"STMicroelectronics","MPN":"TL072CDT","Supplier":"LCSC","SupplierPN":"C6961"}   # SX-IC-007
SSI={"Assembly":"hand (decision 155)","Manufacturer":"Sound Semiconductor","MPN":"SSI2162SS-TU","Supplier":"Electrokit","SupplierPN":"41019302"}
UR=lambda mpn,code: {"Manufacturer":"UNI-ROYAL","MPN":mpn,"Supplier":"LCSC","SupplierPN":code}
EXTRA={"SX-R-118":UR("0805W8F3601T5E","C18359"),"SX-R-119":UR("0805W8F5601T5E","C4382"),"SX-R-120":UR("0805W8F2004T5E","C26112"),
       "SX-R-060":UR("0805W8F1004T5E","C17514"),
       "SX-C-030":{"Manufacturer":"Murata","MPN":"GRM2195C1H153JA01D","Supplier":"LCSC","SupplierPN":"C97907"}}
PROP="Proposed value (decision 220): settled by breadboard test 15"
CAPNOTE="Integrator capacitor, value open (15n, 3n3 or 1n C0G, same footprint): breadboard test 15"
DNPR="DNP: fit a high-value resistor only if a small integrator capacitor needs the low-end DC remedy (AN701 p12)"
s=Sheet()
P=lambda pn,**k: {"ProjectPN":pn,**EXTRA.get(pn,{}),**k}
def R(ref,val,pn,x,y,rot=90,**k): return s.place("Device","R",ref,val,x,y,rot,fp=R0805,props=P(pn,**k))
def C(ref,val,pn,x,y,rot=90,**k): return s.place("Device","C",ref,val,x,y,rot,fp=C0805,props=P(pn,**k))
def CP(ref,x,y,rot=90): return s.place("Device","C_Polarized",ref,"10u 35V",x,y,rot,fp=CP10,props=P("SX-C-024",**B2B))
def D(ref,x,y,rot=0): return s.place("Device","D",ref,"1N4148W",x,y,rot,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003"))
def OA(ref,unit,x,y): return s.place("Amplifier_Operational","TL072",ref,"TL072",x,y,0,unit,SO8,P("SX-IC-007",**ST))
def gnd(at,rot=0): s.power("GNDA",at,rot)
def pgnd(at,rot=0): s.power("GNDPWR",at,rot)
def up(p,d=2.54): return (p[0],p[1]-d)
def dn(p,d=2.54): return (p[0],p[1]+d)
def lt(p,d=2.54): return (p[0]-d,p[1])
def rt(p,d=2.54): return (p[0]+d,p[1])
NOCONNECT=[]
def lab_l(name,at,d=5.08,kind="local",shape=None):   # label on a stub to the left of a point
    s.wire(at,lt(at,d)); s.label(name,lt(at,d),180,kind,shape)
def lab_r(name,at,d=5.08,kind="local",shape=None):
    s.wire(at,rt(at,d)); s.label(name,rt(at,d),0,kind,shape)

def inv_stage(ref,unit,pins,x,y,ins,fbs):
    """Inverting op-amp stage, + input on AGND. ins: input resistors (ref, value, pn, props) in rows going down from
    the - input's row; fbs: feedback parts ("R" or "C", ref, value, pn, props) in rows below the amplifier.
    Returns (left ends of the input resistors, the summing node, the output node)."""
    m,p,o=pins
    a=OA(ref,unit,x,y)
    s.wire(a(p),lt(a(p)),up(lt(a(p)))); gnd(up(lt(a(p))),180)
    xb=x-15.24; xo=x+12.7; ns=(xb,y+2.54)
    s.wire(ns,a(m)); s.wire(a(o),(xo,y))
    rows=[y+2.54]; left=[]
    for i,(rr,val,pn,props) in enumerate(ins):
        yr=y+2.54+i*7.62; r=R(rr,val,pn,x-24.13,yr,**props); s.wire(r(2),(xb,yr)); rows.append(yr); left.append(r(1))
    yf=y+10.16
    for kind,rr,val,pn,props in fbs:
        f=(R if kind=="R" else C)(rr,val,pn,x-1.27,yf,**props); s.wire((xb,yf),f(1)); s.wire(f(2),(xo,yf)); rows.append(yf); last=yf; yf+=7.62
    s.wire(ns,(xb,max(rows))); s.wire((xo,y),(xo,last))
    return left,ns,(xo,y)

def vca(ref,x,y):
    v=s.place("syntsamix","SSI2162_SUM",ref,"SSI2162",x,y,0,fp=SSOP10,props=P("SX-IC-002",**SSI))
    s.wire(v(10),up(v(10),5.08)); s.power("+15V",up(v(10),5.08))
    s.wire(v(6),dn(v(6),10.16)); s.power("-15V",dn(v(6),10.16))   # below the pin names
    s.wire(v(5),dn(v(5),5.08),rt(dn(v(5),5.08),5.08)); gnd(rt(dn(v(5),5.08),5.08))
    NOCONNECT.append(v(1))   # MODE open = Class AB (Class A brings nothing in a filter, AN701 p13)
    return v

def side(Pn,o,y0,sumr,intr,cell,sel_hp,sel_lp,tp):
    rr=lambda n:f"R{n+o}"; cc=lambda n:f"C{n+o}"; dd=lambda n:f"D{n+o}"; n=lambda x:f"{Pn}_{x}"
    # ---- summer: HPN = -(input + low-pass)
    left,_,out=inv_stage(sumr,1,(2,3,1),71.12,y0,[(rr(601),"10k","SX-R-002",{}),(rr(602),"10k","SX-R-002",{})],[("R",rr(603),"10k","SX-R-002",{})])
    lab_l(n("FAC"),left[0],5.08,"hierarchical","input"); lab_l(n("HLP"),left[1]); lab_r(n("HPN"),out)
    # ---- inverter: HP = -HPN, the high-pass output in the input's polarity
    yi=y0+40.64
    left,_,out=inv_stage(sumr.replace("U","U9")+"2",2,(6,5,7),71.12,yi,[(rr(604),"10k","SX-R-002",{})],[("R",rr(605),"10k","SX-R-002",{})])
    lab_l(n("HPN"),left[0]); lab_r(n("HP"),out,10.16); s.tp(tp,n("HP"),rt(out,5.08),"up")
    # ---- integrator 1 input: 10k, the SSI2162 input network (100R + 2n2), and the limiter from the band-pass
    xa=147.32; ya=y0+2.54; a1=(xa,ya)
    r=R(rr(606),"10k","SX-R-002",xa-16.51,ya); lab_l(n("HPN"),r(1)); s.wire(r(2),a1); lab_r(n("HA1"),a1,12.7)
    rc=R(rr(607),"100","SX-R-001",xa-5.08,ya+6.35,0); s.wire((xa-5.08,ya),rc(1))
    c=C(cc(601),"2n2 C0G","SX-C-009",xa-5.08,ya+16.51,0); s.wire(rc(2),c(1)); gnd(c(2))
    yd1,yd2=ya+33.02,ya+40.64; xl=xa-17.78
    s.wire(a1,(xa,yd1)); s.wire((xa,yd1),(xa,yd2))
    d1=D(dd(601),xa-8.89,yd1,0); d2=D(dd(602),xa-8.89,yd2,180)     # antiparallel pair: D601 cathode on the tap, D602 cathode on the cell input
    s.wire(d1(2),(xa,yd1)); s.wire(d2(1),(xa,yd2)); s.wire((xl,yd1),d1(1)); s.wire((xl,yd2),d2(2)); s.wire((xl,yd1),(xl,yd2))
    r=R(rr(608),"10k","SX-R-002",xl-8.89,yd1,Note=PROP); s.wire(r(2),(xl,yd1)); lab_l(n("HBP"),r(1))
    r=R(rr(609),"5k6","SX-R-119",xl,yd2+6.35,0,Note=PROP); s.wire((xl,yd2),r(1)); gnd(r(2))
    # ---- integrator 1 (its cell is in U611, bottom band): band-pass
    _,ns,out=inv_stage(intr,1,(2,3,1),208.28,y0,[],[("C",cc(602),"15n C0G","SX-C-030",{"Note":CAPNOTE}),("R",rr(610),"10M","SX-R-052",{"Note":DNPR})])
    lab_l(n("HB1"),ns,7.62); lab_r(n("HBP"),out)
    # ---- the side's SSI2162: cell A integrator 2 (with the regeneration resistor), cell B damping from the output
    XC=292.1; yc=y0-2.54
    v=vca(cell,XC,yc)
    ia,ib=v(2),v(9)            # (XC-12.7, y0-7.62) and (XC-12.7, y0+2.54)
    xr=XC-36.83
    r=R(rr(611),"10k","SX-R-002",xr,ia[1]); lab_l(n("HBP"),r(1)); s.wire(r(2),ia)
    r=R(rr(612),"33k","SX-R-006",xr,ia[1]-10.16,Note="Regeneration: takes a fixed 0.30 off the damping. "+PROP); lab_l(n("HPN"),r(1))
    s.wire(r(2),(XC-30.48,ia[1]-10.16),(XC-30.48,ia[1]))
    xn=XC-22.86
    rc=R(rr(613),"100","SX-R-001",xn,ia[1]-6.35,180); s.wire((xn,ia[1]),rc(1))
    c=C(cc(603),"2n2 C0G","SX-C-009",xn,ia[1]-16.51,180); s.wire(rc(2),c(1))
    g=dn(rt(c(2),5.08),2.54); s.wire(c(2),rt(c(2),5.08),g); gnd(g)   # ground symbol pointing down beside the capacitor, its text clear of the parts
    r=R(rr(614),"6k2","SX-R-091",xr,ib[1],Note="Damping at the pot's low end. "+PROP); lab_l(n("HP"),r(1)); s.wire(r(2),ib)
    rc=R(rr(615),"100","SX-R-001",xn,ib[1]+6.35,0); s.wire((xn,ib[1]),rc(1))
    c=C(cc(604),"2n2 C0G","SX-C-009",xn,ib[1]+16.51,0); s.wire(rc(2),c(1)); gnd(c(2))
    cf=dn(v(3),7.62); s.wire(v(3),cf); lab_l("HVCF",cf)
    cq=dn(v(8),15.24); s.wire(v(8),cq); lab_l("HVCQ",cq,7.62)
    # both cell outputs into integrator 2's summing node: low-pass
    _,ns,out=inv_stage(intr.replace("U","U9")+"2",2,(6,5,7),XC+43.18,y0,[],[("C",cc(605),"15n C0G","SX-C-030",{"Note":CAPNOTE}),("R",rr(616),"10M","SX-R-052",{"Note":DNPR})])
    j=(XC+17.78,ns[1]); s.wire(v(4),(j[0],v(4)[1]),j); s.wire(v(7),j); s.wire(j,ns); lab_r(n("HLP"),out)
    # ---- output coupling pair (decision 161) and the LPF / HPF select (pressed HPF = high = the HPF switch closes)
    XO=388.62
    c6=CP(cc(606),XO,y0); c7=CP(cc(607),XO+10.16,y0,270); lab_l(n("HP"),c6(1),6.35); s.wire(c6(2),c7(2))
    po=(XO+20.32,y0); s.wire(c7(1),po)
    r=R(rr(617),"100k","SX-R-007",po[0],y0+8.89,0); s.wire(po,r(1)); gnd(r(2))
    XD=426.72; xj=XD+12.7
    for (unit,rot,pin_in,pin_s,pin_d),ys,src in ((sel_hp,y0,None),(sel_lp,y0+35.56,n("FILT"))):
        ref="U620" if unit==1 else f"U9620{unit}"
        d=s.place("Analog_Switch","DG413xY",ref,"DG413DY",XD,ys,rot,unit,SO16,P("SX-IC-005",**VI))
        if src: lab_l(src,d(pin_s),7.62,"hierarchical","input")
        else: s.wire(po,d(pin_s))
        s.wire(d(pin_d),(xj,ys))
        e=up(d(pin_in),2.54) if rot==180 else dn(d(pin_in),2.54)
        s.wire(d(pin_in),e); s.label("MODE_A",e,90 if rot==180 else 270)
    s.wire((xj,y0),(xj,y0+35.56)); lab_r(n("FSEL"),(xj,y0),10.16,"hierarchical","output")

# DG413 (as U108): SW1 (IN 1, D 2, S 3) and SW4 in KiCad's unit 2 (IN 8, D 7, S 6) close on a high input;
# unit 4 (IN 16, D 15, S 14) and unit 3 (IN 9, D 10, S 11) open on it
side("L",0,71.12,"U601","U602","U612",(1,180,1,3,2),(4,180,16,14,15),"TP603")
side("R",30,187.96,"U603","U604","U613",(2,0,8,6,7),(3,180,9,11,10),"TP604")

# ------------------------------------------------------------- bottom band
YS=302.26
# U611: both sides' integrator 1 cells (A = left, B = right), both on the cutoff control
v=vca("U611",60.96,YS)
lab_l("L_HA1",v(2)); lab_r("L_HB1",v(4)); lab_l("R_HA1",v(9)); lab_r("R_HB1",v(7))
vc=dn(v(3),7.62); s.wire(v(3),vc); s.wire(v(8),dn(v(8),7.62)); s.wire(vc,dn(v(8),7.62)); lab_l("HVCF",vc)
# cutoff control: FCV through 3k6 into the four integrator control pins (5k each) with 620R to AGND = 198 mV per octave
hv=(132.08,YS)
r=R("R661","3k6","SX-R-118",121.92,YS,Note=PROP); lab_l("FCV",r(1),5.08,"hierarchical","input"); s.wire(r(2),hv); s.wire(hv,(147.32,YS)); s.label("HVCF",(147.32,YS),0)
r=R("R662","620","SX-R-057",hv[0],YS+6.35,0,Note=PROP); s.wire(hv,r(1)); gnd(r(2))
r=R("R663","12k","SX-R-008",hv[0],YS-6.35,0,Note="DNP: control offset for a smaller integrator capacitor (about 12k for 3n3, 6k8 for 1n), breadboard test 15")
s.wire(r(2),hv); s.wire(r(1),up(r(1),2.54)); s.power("+15V",up(r(1),2.54))
s.tp("TP601","HVCF",(139.7,YS),"down")
# damping control (decision 220): HVCQ = HVCF + 0.025 (QW + 13.8 V) + 0.050 (QLIM + 13.8 V); the offset comes from +15 V
XM=233.68
a=OA("U605",1,XM,YS)
xp=XM-15.24; yp=YS-2.54
s.wire((xp,yp),a(3)); s.wire((xp,yp),(xp,yp-22.86))
MIX="Damping control mix. "+PROP
r=R("R664","100k","SX-R-007",XM-24.13,yp,Note=MIX); s.wire(r(2),(xp,yp)); lab_l("HVCF",r(1))
r=R("R667","2M","SX-R-120",XM-24.13,yp-7.62,Note=MIX+"; with JP182 open it feeds about 3.5 uA into each side's Q current"); s.wire(r(2),(xp,yp-7.62)); lab_l("QLIM",r(1),5.08,"hierarchical","input")
r1=R("R668","2M","SX-R-120",XM-36.83,yp-15.24,Note=MIX); r2=R("R669","2M","SX-R-120",XM-24.13,yp-15.24,Note=MIX)
s.wire(r1(2),r2(1)); s.wire(r2(2),(xp,yp-15.24)); lab_l("QW",r1(1),5.08,"hierarchical","input")
r1=R("R665","1M","SX-R-060",XM-36.83,yp-22.86,Note=MIX); r2=R("R666","470k","SX-R-048",XM-24.13,yp-22.86,Note=MIX)
s.wire(r1(2),r2(1)); s.wire(r2(2),(xp,yp-22.86)); s.wire(r1(1),lt(r1(1),3.81)); s.power("+15V",lt(r1(1),3.81),90)
xn=XM-12.7; xo=XM+12.7
s.wire((xn,YS+2.54),a(2)); s.wire((xn,YS+2.54),(xn,YS+12.7))
rf=R("R671","22k","SX-R-047",XM-1.27,YS+12.7,Note=MIX); s.wire((xn,YS+12.7),rf(1)); s.wire(rf(2),(xo,YS+12.7),(xo,YS)); s.wire(a(1),(xo,YS))
rg=R("R670","150k","SX-R-098",xn,YS+19.05,0,Note=MIX); s.wire((xn,YS+12.7),rg(1)); gnd(rg(2))
s.wire((xo,YS),(XM+25.4,YS)); s.label("HVCQ",(XM+25.4,YS),0); s.tp("TP602","HVCQ",(XM+17.78,YS),"up")
# unused half: a follower on AGND
b=OA("U96052",2,XM+55.88,YS)
s.wire(b(5),lt(b(5)),up(lt(b(5)))); gnd(up(lt(b(5))),180)
s.wire(b(6),lt(b(6)),dn(lt(b(6)),7.62),(b(7)[0]+2.54,b(6)[1]+7.62),rt(b(7)),b(7))
# HPF button: logic only (decision 152); released = LPF, pressed (lit) = HPF
BX=345.44
b=s.place("Switch","SW_Push_DPDT","SW601","HPF (latching)",BX,YS,0,fp="syntsamix:SW_Latching_8.5x8.5mm_CW_GPBS850L",
          props=P("SX-SW-001",Manufacturer="CW Industries",MPN="GPBS850L",Supplier="Electrokit",SupplierPN="41012905",Note="LPF / HPF select (decision 217): released LPF, pressed (lit) HPF; panel position for /system"))
s.wire(b(2),lt(b(2),5.08)); s.power("VDD",lt(b(2),5.08))   # +5V_SW: 50 uA into its 100k (decision 259)
s.wire(b(5),lt(b(5),5.08)); pgnd(lt(b(5),5.08))
nd=(b(3)[0]+10.16,b(3)[1]); s.wire(b(3),nd)
r=R("R673","10k","SX-R-002",nd[0]+10.16,nd[1],Note="Series resistor at the DG413 logic inputs (invariant 10); on the board it sits at U620"); s.wire(nd,r(1)); s.wire(r(2),rt(r(2),3.81)); s.label("MODE_A",rt(r(2),3.81),0)
r=R("R672","100k","SX-R-007",nd[0],nd[1]-7.62,0); s.wire(nd,r(2))
g=lt(up(r(1),2.54),5.08); s.wire(r(1),up(r(1),2.54),g); pgnd(g)
ld=s.place("Device","LED","D661","HPF LED",b(6)[0]+22.86,b(6)[1],0,fp="LED_SMD:LED_0805_2012Metric",props=P("SX-D-017",Manufacturer="Hubei KENTO",MPN="KT-0805W",Supplier="LCSC",SupplierPN="C34499",Note="White as LOW-CUT and BYPASS; colour for /system (decision 117)"))
s.wire(b(6),ld(1))
r=R("R674","12k","SX-R-008",ld(2)[0]+8.89,b(6)[1],270); s.wire(ld(2),r(2)); s.wire(r(1),rt(r(1),3.81)); s.power("+15V",rt(r(1),3.81),270)
NOCONNECT+=[b(1),b(4)]
# supplies: op-amp and switch power units, decoupling
x=40.64; Y2=363.22
for t in ("U96013","U96023","U96033","U96043","U96053"):
    u=OA(t,3,x,Y2); s.wire(u(8),up(u(8),5.08)); s.power("+15V",up(u(8),5.08)); s.wire(u(4),dn(u(4),5.08)); s.power("-15V",dn(u(4),5.08)); x+=17.78
u=s.place("Analog_Switch","DG413xY","U96205","DG413DY",x+5.08,Y2,0,5,SO16,P("SX-IC-005",**VI))
s.wire(u(13),up(u(13),5.08)); s.power("+15V",up(u(13),5.08))
s.wire(u(12),up(u(12),2.54),rt(up(u(12),2.54),5.08)); s.power("VDD",rt(up(u(12),2.54),5.08))   # +5V_SW (decision 259)
s.wire(u(5),dn(u(5),5.08)); gnd(dn(u(5),5.08))
s.wire(u(4),dn(u(4),2.54),rt(dn(u(4),2.54),5.08)); s.power("-15V",rt(dn(u(4),2.54),5.08))
k=671; x=170.18
for i in range(9):
    cpos=C(f"C{k}","100n","SX-C-002",x,Y2-7.62,0); s.power("+15V",cpos(1)); gnd(cpos(2)); k+=1
    cneg=C(f"C{k}","100n","SX-C-002",x,Y2+20.32,0); s.wire(cneg(1),up(cneg(1),2.54)); s.power("-15V",up(cneg(1),2.54),180); gnd(cneg(2)); k+=1
    x+=12.7
c5=C("C689","100n","SX-C-002",x,Y2-7.62,0); s.power("VDD",c5(1)); gnd(c5(2))   # U620's logic supply pin 12 (decisions 257, 259)

HERE=os.path.dirname(os.path.abspath(__file__)); CARD=os.path.dirname(HERE)+'/'
T=os.path.join(HERE,'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump([["kicad_set_project",{"project_dir":CARD.rstrip('/'),"sch_file":CARD+'hpf.kicad_sch'}],["sch_build_circuit",s.build_args()]],open(T+'calls_hpf_wired.json','w'))
json.dump({"no_connect":NOCONNECT},open(T+'hpf_wired_extra.json','w'))
print(len(s.symbols),"symbols",len(s.wires),"wires",len(s.labels),"labels",len(s.powers),"power symbols")
