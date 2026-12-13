# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Master card power sheet, drawn with real wires.

Reference netlist: power_build.py (check_netlist.py power.json).
Regulator blocks follow the channel card (chain_wired.py); +5 V uses an L7805 for the
heavier LED load. AGND/PGND star point (net tie), the frame bond with its lift network, and the rear input
ribbon header J903 (decision 163; the lift switch is on the rear input row board).
"""
SMD={"SX-C-024":dict(Manufacturer="ROQANG",MPN="RVT1V100M0505",Supplier="LCSC",SupplierPN="C72486"),
     "SX-C-025":dict(Manufacturer="ROQANG",MPN="RVT1V470M0605",Supplier="LCSC",SupplierPN="C72522")}   # decision 111 parts, 5.4 mm tall
import json,os
from schlayout import Sheet,pins_of
R0805="Resistor_SMD:R_0805_2012Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
CP47="Capacitor_SMD:CP_Elec_6.3x5.4"; CP10="Capacitor_SMD:CP_Elec_5x5.4"
TO220="Package_TO_SOT_THT:TO-220-3_Vertical"
s=Sheet()
P=lambda pn,**k: {"ProjectPN":pn,**k}
def R(ref,val,pn,x,y,rot=0): return s.place("Device","R",ref,val,x,y,rot,fp=R0805,props=P(pn,**SMD.get(pn,{})))
def C(ref,val,pn,x,y,rot=0): return s.place("Device","C",ref,val,x,y,rot,fp=C0805,props=P(pn,**SMD.get(pn,{})))
def CP(ref,val,pn,fp,x,y,rot=0): return s.place("Device","C_Polarized",ref,val,x,y,rot,fp=fp,props=P(pn,**SMD.get(pn,{})))
def D(ref,val,pn,fp,x,y,rot): return s.place("Device","D",ref,val,x,y,rot,fp=fp,props=P(pn,**SMD.get(pn,{})))
def gnd(at,rot=0): s.power("GNDA",at,rot)
def pgnd(at,rot=0): s.power("GNDPWR",at,rot)
def up(p,d=2.54): return (p[0],p[1]-d)
def dn(p,d=2.54): return (p[0],p[1]+d)
def lt(p,d=2.54): return (p[0]-d,p[1])
def rt(p,d=2.54): return (p[0]+d,p[1])

# ------------------------------------------------------------- power ribbon in (from the power board)
# 10-way ribbon since decision 224, three conductors per rail: pins 1-3 V-, 4-7 PGND, 8-10 V+ (docs/CHAIN.md)
j=s.place("Connector_Generic","Conn_02x05_Odd_Even","J901","POWER IN",60.96,180.34,0,fp="Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical",
          props=P("SX-CONN-031",Manufacturer="Wurth Elektronik",MPN="61201021621",Supplier="Mouser",SupplierPN="710-61201021621",Note="10-pin shrouded keyed box header: 1-3 V-, 4-7 PGND, 8-10 V+ (docs/CHAIN.md, decision 224); +/-20 V, not a Eurorack power header"))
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
u=s.place("Regulator_Linear","LM317_TO-220","U901","LM317",XU,Y1,0,fp=TO220,props=P("SX-IC-010",Manufacturer="onsemi",MPN="LM317TG",Supplier="Mouser",SupplierPN="863-LM317TG"))
vin=rail_in(Y1,"+20V_RAW","TP901","up","C901","C902",False); s.wire(vin,u(3))
s.wire((119.38,Y1),(119.38,Y1+12.7)); s.label("+20V_RAW",(119.38,Y1+12.7),270,"hierarchical","output")   # to the relay drop-out comparator (Master out sheet)
d=D("D901","1N4148W","SX-D-003","Diode_SMD:D_SOD-123",XU,Y1-7.62,0)
s.wire(vin,(vin[0],Y1-7.62),d(1)); s.wire(d(2),(177.8,Y1-7.62),(177.8,Y1))
s.wire(u(2),(177.8,Y1)); rail_out(Y1,(177.8,Y1),(185.42,195.58,208.28,218.44,228.6,233.68,238.76))
adj=u(1)
r2=R("R902","2k2","SX-R-049",XU,adj[1]+3.81); gnd(r2(2))
ca=CP("C903","10u 35V","SX-C-024",CP10,175.26,adj[1]+3.81); gnd(ca(2))
r1=R("R901","200","SX-R-010",185.42,Y1+3.81)
d2=D("D902","1N4148W","SX-D-003","Diode_SMD:D_SOD-123",195.58,Y1+3.81,270)
x=adj
for xx in (175.26,185.42,195.58): s.wire(x,(xx,adj[1])); x=(xx,adj[1])
co=CP("C904","10u 35V","SX-C-024",CP10,208.28,Y1+3.81); gnd(co(2))
cc=C("C905","100n","SX-C-002",218.44,Y1+3.81); gnd(cc(2))
ds=D("D905","SS14","SX-D-007","Diode_SMD:D_SMA",228.6,Y1+3.81,270); gnd(ds(2))
s.tp("TP903","+15V",(233.68,Y1),"up"); s.power("+15V",(238.76,Y1))

Y2=236.22
u=s.place("Regulator_Linear","LM337_TO220","U902","LM337",XU,Y2,0,fp=TO220,props=P("SX-IC-011",Manufacturer="onsemi",MPN="LM337TG",Supplier="Mouser",SupplierPN="863-LM337TG"))
# board-mount TO-220 heatsinks (decision 95): tabs are live (LM317 = +15 V, LM337 = raw -20 V), keep them apart or insulate
for ref,y in (("HS901",Y1),("HS902",Y2)):
    s.place("Mechanical","Heatsink",ref,"637-10ABPE",XU+48.26,y-25.4,0,fp="",props=P("SX-MECH-002",Manufacturer="Wakefield Thermal",MPN="637-10ABPE",Supplier="Mouser",SupplierPN="567-637-10ABPE",Note="Decision 174: vertical board mount on the underside, 25.4 mm deep, 12.67 C/W; live at the regulator tab: keep 3 mm from the other heatsink, the frame and the cover; footprint at layout (two solder pins on 25.4 mm centres)"))

vin=rail_in(Y2,"-20V_RAW","TP902","down","C906","C907",True); s.wire(vin,u(2))
s.wire((119.38,Y2),(119.38,Y2-12.7)); s.label("-20V_RAW",(119.38,Y2-12.7),90,"hierarchical","output")   # to the relay drop-out comparator (Master out sheet, decision 128)
d=D("D903","1N4148W","SX-D-003","Diode_SMD:D_SOD-123",XU,Y2+7.62,180)
s.wire(vin,(vin[0],Y2+7.62),d(2)); s.wire(d(1),(177.8,Y2+7.62),(177.8,Y2))
s.wire(u(3),(177.8,Y2)); rail_out(Y2,(177.8,Y2),(185.42,195.58,208.28,218.44,228.6,233.68,238.76))
adj=u(1)
r4=R("R904","2k2","SX-R-049",XU,adj[1]-3.81); gnd(r4(1),180)
ca=CP("C908","10u 35V","SX-C-024",CP10,175.26,adj[1]-3.81); gnd(ca(1),180)
r3=R("R903","200","SX-R-010",185.42,Y2-3.81)
d4=D("D904","1N4148W","SX-D-003","Diode_SMD:D_SOD-123",195.58,Y2-3.81,270)
x=adj
for xx in (175.26,185.42,195.58): s.wire(x,(xx,adj[1])); x=(xx,adj[1])
co=CP("C909","10u 35V","SX-C-024",CP10,208.28,Y2-3.81); gnd(co(1),180)
cc=C("C910","100n","SX-C-002",218.44,Y2+3.81); gnd(cc(2))
ds=D("D906","SS14","SX-D-007","Diode_SMD:D_SMA",228.6,Y2-3.81,270); gnd(ds(1),180)
s.tp("TP904","-15V",(233.68,Y2),"down"); s.power("-15V",(238.76,Y2))

# ------------------------------------------------------------- +5 V (L7805, TO-220) for logic and LEDs
Y3=279.4
u=s.place("Regulator_Linear","L7805","U903","L7805",160.02,Y3,0,fp=TO220,props=P("SX-IC-016",Manufacturer="STMicroelectronics",MPN="L7805CV"))
s.power("+15V",(142.24,Y3)); s.wire((142.24,Y3),(147.32,Y3)); s.wire((147.32,Y3),u(1))
c=C("C911","100n","SX-C-002",147.32,Y3+3.81); pgnd(c(2))
s.wire(u(2),dn(u(2),2.54)); pgnd(dn(u(2),2.54))
x=u(3)
for xx in (175.26,180.34,185.42): s.wire(x,(xx,Y3)); x=(xx,Y3)
c=CP("C912","10u 35V","SX-C-024",CP10,175.26,Y3+3.81); pgnd(c(2))
s.tp("TP905","+5V",(180.34,Y3),"up"); s.power("+5V",(185.42,Y3))
pgnd((200.66,Y3+7.62)); s.tp("TP906","PGND",(200.66,Y3+7.62),"up")

# ------------------------------------------------------------- system star point: AGND meets PGND here only
nt=s.place("Device","NetTie_2","NT901","STAR POINT",76.2,264.16,0,fp="NetTie:NetTie-2_SMD_Pad2.0mm",props=P("none (PCB net tie)",Note="The only AGND-PGND connection in the system (docs/CHAIN.md); place where the power ribbon enters"))
s.wire(nt(1),lt(nt(1),5.08)); gnd(lt(nt(1),5.08)); s.wire(nt(2),rt(nt(2),5.08)); pgnd(rt(nt(2),5.08))
s.power("PWR_FLAG",(55.88,256.54)); s.wire((55.88,256.54),(55.88,261.62)); gnd((55.88,261.62))
# frame bond with ground lift: closed = frame on the star point, open = through 100R || 100n.
# The lift switch SW901 sits on the rear input row board (decision 163): CHASSIS goes out on J903 pin 26 and comes
# back closed on pin 25, which lands on AGND here; route pin 25 straight to the star point NT901 at layout.
fr=s.place("Connector_Generic","Conn_01x01","J902","FRAME",40.64,304.8,0,fp="MountingHole:MountingHole_3.2mm_M3_Pad",props=P("none (PCB mounting hole)",Note="Frame bond screw to the metal frame rail"))
ch=rt(fr(1),7.62); s.wire(fr(1),ch)
for xx in (58.42,73.66,88.9): s.wire(ch,(xx,ch[1])); ch=(xx,ch[1])
s.label("CHASSIS",(58.42,304.8),0)
rl=s.place("Device","R","R905","100",73.66,314.96,0,fp=R0805,props=P("SX-R-001"))
cl=s.place("Device","C","C913","100n 100V",88.9,314.96,0,fp=C0805,props=P("SX-C-013"))
for p1,p2 in ((rl(1),rl(2)),(cl(1),cl(2))):
    s.wire((p1[0],304.8),p1); s.wire(p2,dn(p2,2.54)); gnd(dn(p2,2.54))

def ribbon_header(h,pins,label):
    """Header pins: grounds on one vertical bar per side (one ground symbol below the last pin), signals on stubs
    that cross the bar without a junction and end in label(net, at, rot)."""
    for left in (True,False):
        side=[p for p in pins if (p%2==1)==left]; sg=-1 if left else 1
        xb=h(side[0])[0]+sg*5.08; gy=[]
        for p in side:
            a=h(p)
            if pins[p]=="G": s.wire(a,(xb,a[1])); gy.append(a[1])
            else: e=(a[0]+sg*12.7,a[1]); s.wire(a,e); label(pins[p],e,180 if left else 0)
        yb=max(h(p)[1] for p in side)+5.08
        s.wire((xb,min(gy)),(xb,yb)); gnd((xb,yb))

# ------------------------------------------------------------- rear input ribbon (decision 163)
# 26-pin shrouded keyed IDC header to the rear input row board (AUX returns, SC EXT, ground lift); pin n = ribbon conductor n.
# Balanced pairs with a ground between them; jack sleeves return on the ground pins; 25/26 = ground-lift switch.
IN_PINS={1:"G",2:"RET1_L+",3:"RET1_L-",4:"G",5:"RET1_R+",6:"RET1_R-",7:"G",8:"RET2_L+",9:"RET2_L-",10:"G",
         11:"RET2_R+",12:"RET2_R-",13:"G",14:"EXT_T",15:"G",16:"EXT_SEL",17:"G",18:"G",19:"G",20:"G",21:"G",22:"G",
         23:"G",24:"G",25:"G",26:"CHASSIS"}
h=s.place("Connector_Generic","Conn_02x13_Odd_Even","J903","REAR INPUTS",330.2,195.58,0,fp="Connector_IDC:IDC-Header_2x13_P2.54mm_Vertical",
          props=P("SX-CONN-017",Manufacturer="Wurth Elektronik",MPN="61202621621",Supplier="Mouser",SupplierPN="710-61202621621",
                  Note="26-pin shrouded keyed box header to the rear input row board (decision 163); pin 25 = lift return to the star point; hand-soldered"))
ribbon_header(h,IN_PINS,lambda net,e,rot: s.label(net,e,rot) if net=="CHASSIS" else s.label(net,e,rot,"hierarchical","output"))

# ------------------------------------------------------------- ESD (decision 210, invariant 10)
# J903 input clamps: the system TVS (SX-D-019, bidirectional, 24 V standoff) from each jack line to AGND, placed at the
# header, ahead of the 10 kOhm receiver legs and the 100 kOhm SC EXT buffer; the same part on both legs of a pair.
TVS=P("SX-D-019",Manufacturer="hongjiacheng",MPN="H24VND3BA",Supplier="LCSC",SupplierPN="C20615815",Note="ESD clamp at J903 (decision 210)")
for i,net in enumerate(("RET1_L+","RET1_L-","RET1_R+","RET1_R-","RET2_L+","RET2_L-","RET2_R+","RET2_R-","EXT_T")):
    x=307.34+i*15.24; tv=s.place("Device","D_TVS",f"D{907+i}","H24VND3BA",x,269.24,270,fp="Diode_SMD:D_SOD-323",props=dict(TVS))
    e=up(tv(1),5.08); s.wire(tv(1),e); s.label(net,e,90); gnd(tv(2))
# AGND-PGND stitching: two 2.2 nF C0G 50 V (SX-C-009, basic; decision 212); layout puts one near the panel controls
# and one near J101 and the power header. High frequency only: the DC and audio-band join stays NT901.
for c,xx in (("C914",104.14),("C915",119.38)):
    k=s.place("Device","C",c,"2n2 C0G",xx,264.16,90,fp=C0805,props=P("SX-C-009",Note="AGND-PGND ESD stitching (decision 212)"))
    s.wire(k(1),lt(k(1),2.54),dn(lt(k(1),2.54),2.54)); gnd(dn(lt(k(1),2.54),2.54))
    s.wire(k(2),rt(k(2),2.54),dn(rt(k(2),2.54),2.54)); pgnd(dn(rt(k(2),2.54),2.54))

HERE=os.path.dirname(os.path.abspath(__file__)); CARD=os.path.dirname(HERE)+'/'
T=os.path.join(HERE,'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump([["kicad_set_project",{"project_dir":CARD.rstrip('/'),"sch_file":CARD+'power.kicad_sch'}],["sch_build_circuit",s.build_args()]],open(T+'calls_power_wired.json','w'))
json.dump({"no_connect":[]},open(T+'power_wired_extra.json','w'))
print(len(s.symbols),"symbols",len(s.wires),"wires",len(s.labels),"labels",len(s.powers),"power symbols")
