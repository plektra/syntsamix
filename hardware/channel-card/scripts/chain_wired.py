# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Chain and power sheet, drawn with real wires.

Reference netlist: chain_build.py (check_netlist.py chain.json).
Layout: audio header (top) and power header (left), one each on the multi-drop
chain cables (decision 175; power 2x5 since decision 224), LM317 (+15 V),
LM337 (-15 V) and 78L05 (+5 V) regulators (middle), with their test pads, and
the zener VEE for the routing CD4052Bs (bottom left).
"""
import json,os
from schlayout import Sheet,pins_of
R0805="Resistor_SMD:R_0805_2012Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
CP47="Capacitor_SMD:CP_Elec_6.3x5.4"; CP10="Capacitor_SMD:CP_Elec_5x5.4"   # decision 111: SMD, 5.4 mm tall
D2PAK="Package_TO_SOT_SMD:TO-263-2"   # decision 110: tab soldered to copper on both layers
s=Sheet()
P=lambda pn,**k: {"ProjectPN":pn,**k}
def R(ref,val,pn,x,y,rot=0): return s.place("Device","R",ref,val,x,y,rot,fp=R0805,props=P(pn))
def C(ref,val,pn,x,y,rot=0): return s.place("Device","C",ref,val,x,y,rot,fp=C0805,props=P(pn))
SMDCP={"SX-C-025":dict(Manufacturer="ROQANG",MPN="RVT1V470M0605",Supplier="LCSC",SupplierPN="C72522"),
       "SX-C-024":dict(Manufacturer="ROQANG",MPN="RVT1V100M0505",Supplier="LCSC",SupplierPN="C72486")}
def CP(ref,val,pn,fp,x,y,rot=0): return s.place("Device","C_Polarized",ref,val,x,y,rot,fp=fp,props=P(pn,**SMDCP[pn]))
def D(ref,val,pn,fp,x,y,rot): return s.place("Device","D",ref,val,x,y,rot,fp=fp,props=P(pn))
def gnd(at,rot=0): s.power("GNDA",at,rot)
def pgnd(at,rot=0): s.power("GNDPWR",at,rot)
def up(p,d=2.54): return (p[0],p[1]-d)
def dn(p,d=2.54): return (p[0],p[1]+d)
def lt(p,d=2.54): return (p[0]-d,p[1])
def rt(p,d=2.54): return (p[0]+d,p[1])

# ------------------------------------------------------------- audio header on the multi-drop cable (decision 175)
AUDIO={2:"MAIN_L",4:"MAIN_R",6:"COMP_L",8:"COMP_R",10:"AUX1_L",12:"AUX1_R",14:"AUX2_L",16:"AUX2_R",
       18:"CUE_L",20:"CUE_R",22:"SC",24:"SC_ENV",26:"FLT1_L",28:"FLT1_R",30:"FLT2_L",32:"FLT2_R",34:"PFL_ACT"}
NOCONNECT=[]
j=s.place("Connector_Generic","Conn_02x17_Odd_Even","J501","AUDIO",60.96,101.6,0,fp="Connector_IDC:IDC-Header_2x17_P2.54mm_Vertical",
          props=P("SX-CONN-007",Manufacturer="Wurth Elektronik",MPN="61203421621",Supplier="Mouser",SupplierPN="710-61203421621",Note="34-pin shrouded keyed box header, pinout docs/CHAIN.md; underside, pin 1 toward the front (decisions 109, 175)"))
bx=j(1)[0]-2.54
for p in range(1,35,2): s.wire(j(p),(bx,j(p)[1]))
for y1,y2 in zip([j(p)[1] for p in range(1,35,2)],[j(p)[1] for p in range(3,35,2)]): s.wire((bx,y1),(bx,y2))
s.wire((bx,j(33)[1]),(bx,j(33)[1]+2.54)); gnd((bx,j(33)[1]+2.54))
for p,net in AUDIO.items():
    e=rt(j(p),5.08); s.wire(j(p),e)
    s.label(net,e,0,"hierarchical","output" if net=="SC_ENV" else "input")

# ------------------------------------------------------------- power header on the multi-drop cable (decisions 175, 224)
# 10-way ribbon, three conductors per rail: pins 1-3 V-, 4-7 PGND, 8-10 V+ (docs/CHAIN.md)
for ref,y,val in (("J503",180.34,"POWER"),):
    j=s.place("Connector_Generic","Conn_02x05_Odd_Even",ref,val,60.96,y,0,fp="Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical",
              props=P("SX-CONN-031",Manufacturer="Wurth Elektronik",MPN="61201021621",Supplier="Mouser",SupplierPN="710-61201021621",Note="10-pin shrouded keyed box header: 1-3 V-, 4-7 PGND, 8-10 V+ (docs/CHAIN.md, decision 224); +/-20 V, not a Eurorack power header; underside, pin 1 toward the front (decisions 109, 175)"))
    for side,(vm,pg_,vp),x in (("L",((1,3),(5,7),(9,)),j(1)[0]-5.08),("R",((2,),(4,6),(8,10)),j(2)[0]+5.08)):
        for grp in (vm,pg_,vp):
            for p in grp: s.wire(j(p),(x,j(p)[1]))
            if len(grp)>1: s.wire((x,j(grp[0])[1]),(x,j(grp[-1])[1]))
        gp=pg_[0]
        pg=(x+(-17.78 if side=="L" else 10.16),j(gp)[1])   # left: beyond the rail labels, so the PGND text clears +20V_RAW
        s.wire((x,j(gp)[1]),pg); pgnd(pg,90 if side=="L" else 270)
        e1=(x+(-7.62 if side=="L" else 7.62),j(vm[0])[1]); s.wire((x,j(vm[0])[1]),e1); s.label("-20V_RAW",e1,180 if side=="L" else 0)
        e2=(x+(-7.62 if side=="L" else 7.62),j(vp[-1])[1]); s.wire((x,j(vp[-1])[1]),e2); s.label("+20V_RAW",e2,180 if side=="L" else 0)
s.power("PWR_FLAG",(40.64,200.66)); s.wire((40.64,200.66),(40.64,205.74)); pgnd((40.64,205.74))

# ------------------------------------------------------------- +15 V (LM317) and -15 V (LM337)
XU=165.1   # regulator centre; VI at XU-7.62, VO at XU+7.62, ADJ below (LM317) / above (LM337)
def rail_in(y,label,tpref,flag_dir,cap47,cap100,neg):
    s.label(label,(119.38,y),180)
    x=(119.38,y)
    for xx in (124.46,132.08,137.16,142.24,152.4): s.wire(x,(xx,y)); x=(xx,y)
    s.power("PWR_FLAG",(124.46,y-5.08) if flag_dir=="up" else (124.46,y+5.08)); s.wire((124.46,y),(124.46,y-5.08) if flag_dir=="up" else (124.46,y+5.08))
    if neg: c=CP(cap47,"47u 35V","SX-C-025",CP47,132.08,y-3.81); pgnd(c(1),180)
    else:   c=CP(cap47,"47u 35V","SX-C-025",CP47,132.08,y+3.81); pgnd(c(2))
    c=C(cap100,"100n","SX-C-002",142.24,y+3.81); pgnd(c(2))
    s.tp(tpref,label,(137.16,y),flag_dir)
    return (152.4,y)
def rail_out(y,vo,stops):
    x=vo
    for xx in stops: s.wire(x,(xx,y)); x=(xx,y)

Y1=180.34
u=s.place("Regulator_Linear","LM317_TO-263","U501","LM317",XU,Y1,0,fp=D2PAK,props=P("SX-IC-022",Manufacturer="onsemi",MPN="LM317D2TR4G",Supplier="LCSC",SupplierPN="C12848"))
vin=rail_in(Y1,"+20V_RAW","TP501","up","C501","C502",False); s.wire(vin,u(3))
d=D("D501","1N4148W","SX-D-003","Diode_SMD:D_SOD-123",XU,Y1-7.62,0)
s.wire(vin,(vin[0],Y1-7.62),d(1)); s.wire(d(2),(177.8,Y1-7.62),(177.8,Y1))
s.wire(u(2),(177.8,Y1)); rail_out(Y1,(177.8,Y1),(185.42,195.58,208.28,218.44,228.6,233.68,238.76))
adj=u(1)
r2=R("R502","2k2","SX-R-049",XU,adj[1]+3.81); gnd(r2(2))
ca=CP("C503","10u 35V","SX-C-024",CP10,175.26,adj[1]+3.81); gnd(ca(2))
r1=R("R501","200","SX-R-010",185.42,Y1+3.81)
d2=D("D502","1N4148W","SX-D-003","Diode_SMD:D_SOD-123",195.58,Y1+3.81,270)
x=adj
for xx in (175.26,185.42,195.58): s.wire(x,(xx,adj[1])); x=(xx,adj[1])
co=CP("C504","10u 35V","SX-C-024",CP10,208.28,Y1+3.81); gnd(co(2))
cc=C("C505","100n","SX-C-002",218.44,Y1+3.81); gnd(cc(2))
ds=D("D505","SS14","SX-D-007","Diode_SMD:D_SMA",228.6,Y1+3.81,270); gnd(ds(2))
s.tp("TP503","+15V",(233.68,Y1),"up"); s.power("+15V",(238.76,Y1))

Y2=236.22
u=s.place("Regulator_Linear","LM337_TO263","U502","LM337",XU,Y2,0,fp=D2PAK,props=P("SX-IC-023",Manufacturer="onsemi",MPN="LM337D2TR4G",Supplier="LCSC",SupplierPN="C232416"))
vin=rail_in(Y2,"-20V_RAW","TP502","down","C506","C507",True); s.wire(vin,u(2))
d=D("D503","1N4148W","SX-D-003","Diode_SMD:D_SOD-123",XU,Y2+7.62,180)
s.wire(vin,(vin[0],Y2+7.62),d(2)); s.wire(d(1),(177.8,Y2+7.62),(177.8,Y2))
s.wire(u(3),(177.8,Y2)); rail_out(Y2,(177.8,Y2),(185.42,195.58,208.28,218.44,228.6,233.68,238.76))
adj=u(1)
r4=R("R504","2k2","SX-R-049",XU,adj[1]-3.81); gnd(r4(1),180)
ca=CP("C508","10u 35V","SX-C-024",CP10,175.26,adj[1]-3.81); gnd(ca(1),180)
r3=R("R503","200","SX-R-010",185.42,Y2-3.81)
d4=D("D504","1N4148W","SX-D-003","Diode_SMD:D_SOD-123",195.58,Y2-3.81,270)
x=adj
for xx in (175.26,185.42,195.58): s.wire(x,(xx,adj[1])); x=(xx,adj[1])
co=CP("C509","10u 35V","SX-C-024",CP10,208.28,Y2-3.81); gnd(co(1),180)
cc=C("C510","100n","SX-C-002",218.44,Y2+3.81); gnd(cc(2))
ds=D("D506","SS14","SX-D-007","Diode_SMD:D_SMA",228.6,Y2-3.81,270); gnd(ds(1),180)
s.tp("TP504","-15V",(233.68,Y2),"down"); s.power("-15V",(238.76,Y2))

# ------------------------------------------------------------- +5 V (78L05) for logic and LEDs
Y3=279.4
u=s.place("Regulator_Linear","L78L05_SOT89","U503","78L05",160.02,Y3,0,fp="Package_TO_SOT_SMD:SOT-89-3",props=P("SX-IC-012",Manufacturer="UTC",MPN="78L05G-AB3-R",Supplier="LCSC",SupplierPN="C71136"))   # pins 1 O 2 G 3 I (UTC QW-R101-001.R; -AB3-C differs)
# 2 x 150 Ω in front of the regulator: the resistors take part of the heat (decision 193)
RU=dict(Manufacturer="UNI-ROYAL",MPN="0805W8F1500T5E",Supplier="LCSC",SupplierPN="C17471")
ra,rb=(s.place("Device","R",ref,"150",xx,Y3,90,fp=R0805,props=P("SX-R-117",**RU)) for ref,xx in (("R506",127.0),("R507",138.43)))
s.power("+15V",(119.38,Y3)); s.wire((119.38,Y3),ra(1)); s.wire(ra(2),rb(1)); s.wire(rb(2),(147.32,Y3)); s.wire((147.32,Y3),u(3))
s.wire((147.32,Y3),(147.32,Y3-5.08)); s.power("PWR_FLAG",(147.32,Y3-5.08))
c=C("C511","100n","SX-C-002",147.32,Y3+3.81); pgnd(c(2))
s.wire(u(2),dn(u(2),2.54)); pgnd(dn(u(2),2.54))
x=u(1)
for xx in (175.26,180.34,185.42): s.wire(x,(xx,Y3)); x=(xx,Y3)
c=CP("C512","10u 35V","SX-C-024",CP10,175.26,Y3+3.81); pgnd(c(2))
s.tp("TP505","+5V",(180.34,Y3),"up"); s.power("+5V",(185.42,Y3))
# the switch chips' own +5 V (net +5V_SW, drawn with the VDD symbol that post_wired.py renames): their ground pin and 100 nF are
# on AGND while +5 V returns to PGND, so R508 keeps the capacitors from joining the grounds (decision 259)
r=s.place("Device","R","R508","1k",238.76,Y3,90,fp=R0805,props=P("SX-R-035",Note="Feeds the six switch chips' +5 V; keeps their decoupling from joining AGND and PGND (decision 259)"))
s.power("+5V",(228.6,Y3)); s.wire((228.6,Y3),r(1)); s.wire(r(2),(248.92,Y3)); s.wire((248.92,Y3),(256.54,Y3)); s.power("VDD",(256.54,Y3))
s.wire((248.92,Y3),(248.92,Y3-5.08)); s.power("PWR_FLAG",(248.92,Y3-5.08))
pgnd((200.66,Y3+7.62)); s.tp("TP506","PGND",(200.66,Y3+7.62),"up")

# ------------------------------------------------------------- VEE (about -6.2 V) for the routing CD4052Bs (decision 183)
XV=96.52
r=R("R505","10k","SX-R-002",XV,Y3-8.89); s.wire(r(1),up(r(1),2.54)); s.power("-15V",up(r(1),2.54),180)
v=(XV,Y3); s.wire(r(2),v)
z=s.place("Device","D_Zener","D507","6V2",XV+10.16,Y3,180,fp="Diode_SMD:D_SOD-123",props=P("SX-D-001"))
s.wire(v,z(2)); s.wire(z(1),rt(z(1),2.54)); gnd(rt(z(1),2.54))
e=(XV-12.7,Y3); s.wire(v,(XV-5.08,Y3),e); s.tp("TP507","VEE",(XV-5.08,Y3),"down"); s.power("VEE",e,90)
s.power("PWR_FLAG",up(e,5.08)); s.wire(up(e,5.08),e)
s.power("PWR_FLAG",(210.82,Y3+2.54)); s.wire((210.82,Y3+2.54),(210.82,Y3+7.62)); gnd((210.82,Y3+7.62))

# ------------------------------------------------------------- AGND-PGND stitching for ESD (decision 210)
# Two 2.2 nF C0G 50 V (SX-C-009, basic; decision 210 erratum): layout puts one near the panel controls and one near J501/J503
for c,xx in (("C513",233.68),("C514",254.0)):
    k=s.place("Device","C",c,"2n2 C0G",xx,Y3+15.24,90,fp=C0805,props=P("SX-C-009",Note="AGND-PGND ESD stitching (decision 210)"))
    s.wire(k(1),lt(k(1),2.54),dn(lt(k(1),2.54),2.54)); gnd(dn(lt(k(1),2.54),2.54))
    s.wire(k(2),rt(k(2),2.54),dn(rt(k(2),2.54),2.54)); pgnd(dn(rt(k(2),2.54),2.54))

HERE=os.path.dirname(os.path.abspath(__file__)); CARD=os.path.dirname(HERE)+'/'
T=os.path.join(HERE,'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump([["kicad_set_project",{"project_dir":CARD.rstrip('/'),"sch_file":CARD+'chain.kicad_sch'}],["sch_build_circuit",s.build_args()]],open(T+'calls_chain_wired.json','w'))
json.dump({"no_connect":NOCONNECT},open(T+'chain_wired_extra.json','w'))
print(len(s.symbols),"symbols",len(s.wires),"wires",len(s.labels),"labels",len(s.powers),"power symbols")
