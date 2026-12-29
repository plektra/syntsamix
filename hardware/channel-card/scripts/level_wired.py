# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Level sheet, drawn with real wires (pilot for readable sheets).

Same parts, references and connections as level_build.py, which stays the
reference netlist: check_netlist.py level.json compares this drawing with it.
Layout: L and R audio rows across the top (input network, SSI2162, I-V stage,
polarity inverter), the fader-law control circuit below, the BALANCE control at the
right (decision 227), then the MUTE and DUCK
buttons (their spare pole switches the control voltage, decision 142) and the supply decoupling.
"""
import json,os
from schlayout import Sheet,pins_of
R0805="Resistor_SMD:R_0805_2012Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
SO8="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"; SO16="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"   # decision 111: SMD bipolar, 5.4 mm tall
CP10="Capacitor_SMD:CP_Elec_5x5.4"   # decisions 161, 249: two 47 µF electrolytics back to back (− to −) per coupling position
B2B={"Manufacturer":"ROQANG","MPN":"RVE1V470M0505","Supplier":"LCSC","SupplierPN":"C41435082"}   # SX-C-032
TI={"Manufacturer":"Texas Instruments"}; VI={"Manufacturer":"Vishay"}
ST={"Manufacturer":"STMicroelectronics","MPN":"TL072CDT","Supplier":"LCSC","SupplierPN":"C6961"}   # SX-IC-007, JLCPCB basic (decision 137)
s=Sheet()
P=lambda pn,**k: {"ProjectPN":pn,**k}
def R(ref,val,pn,x,y,rot=90,fp=R0805,**k): return s.place("Device","R",ref,val,x,y,rot,fp=fp,props=P(pn,**k))
def C(ref,val,pn,x,y,rot=90,fp=C0805,**k): return s.place("Device","C",ref,val,x,y,rot,fp=fp,props=P(pn,**k))
def CP(ref,x,y,rot=90): return s.place("Device","C_Polarized",ref,"47u 35V",x,y,rot,fp=CP10,props=P("SX-C-032",**B2B))
SYM={"OPA2171":"Opamp_Dual"}; MPN={"OPA2171":{"MPN":"OPA2171AIDR"},"TL072":ST}   # no OPA2171 symbol in the KiCad library; same pinout
def OA(part,ref,unit,x,y,pn): return s.place("Amplifier_Operational",SYM.get(part,part),ref,part,x,y,0,unit,SO8,P(pn,**{**TI,**MPN.get(part,{})}))
def gnd(at,rot=0): s.power("GNDA",at,rot)       # renamed to AGND in post-processing
def pgnd(at,rot=0): s.power("GNDPWR",at,rot)    # renamed to PGND in post-processing
def up(p,d=2.54): return (p[0],p[1]-d)
def dn(p,d=2.54): return (p[0],p[1]+d)
def lt(p,d=2.54): return (p[0]-d,p[1])
def rt(p,d=2.54): return (p[0]+d,p[1])

# ------------------------------------------------------------- VCA chip
XV,YV=175.26,101.6
v=s.place("syntsamix","SSI2162","U201","SSI2162",XV,YV,0,fp="Package_SO:SSOP-10_3.9x4.9mm_P1.00mm",
          props=P("SX-IC-002",Assembly="hand (decision 155)",Manufacturer="Sound Semiconductor",MPN="SSI2162SS-TU",Supplier="Electrokit",SupplierPN="41019302"))
s.wire(v(10),up(v(10),5.08)); s.power("+15V",up(v(10),5.08))
s.wire(v(6),dn(v(6),5.08)); s.power("-15V",dn(v(6),5.08))
s.wire(v(5),dn(v(5),5.08),rt(dn(v(5),5.08),5.08)); gnd(rt(dn(v(5),5.08),5.08))
# control inputs VC1 (left) and VC2 (right), apart since BALANCE (decision 227)
for pin,net,d in ((3,"VC_L",7.62),(8,"VC_R",12.7)):
    e=dn(v(pin),d); f=(v(3)[0]-5.08,e[1]); s.wire(v(pin),e,f); s.label(net,f,180)
# mode resistor (DNP = Class AB)
m=up(v(1),7.62); s.wire(v(1),m,lt(m,7.62))
r=R("R206","14k3","SX-R-030",m[0]-7.62,m[1]-3.81,0,Note="DNP = Class AB (default); fit for Class A, mode current about 1 mA (datasheet Rev 1.2)")
s.wire(r(1),up(r(1),2.54)); s.power("+15V",up(r(1),2.54))

# ------------------------------------------------------------- audio rows
def audio(Pn,o,y,iin,iout,iv,inv,rc_up):
    c=lambda n:f"C{n+o+20}"; rr=lambda n:f"R{n+o}"
    x0=30.48
    s.wire((x0,y),(41.91,y)); s.label(f"{Pn}_POSTFILT",(x0,y),180,"hierarchical","input")
    ci=CP(c(201),45.72,y); cj=CP(c(215),55.88,y,270); s.wire(ci(2),cj(2))   # back to back (decision 160)
    ri=R(rr(201),"10k","SX-R-002",68.58,y)
    s.wire(cj(1),ri(1))
    node=(78.74,y); s.wire(ri(2),node)
    # input stability network 110R + 2n2 (up for L, down for R)
    sgn=-1 if rc_up else 1
    rot=0
    rn=R(rr(202),"100","SX-R-001",node[0],y+sgn*11.43,rot)
    cn=C(c(202),"2n2 C0G","SX-C-009",node[0],y+sgn*26.67,rot)
    if rc_up:
        s.wire(node,rn(2)); s.wire(rn(1),cn(2)); gnd(cn(1),180)
    else:
        s.wire(node,rn(1)); s.wire(rn(2),cn(1)); gnd(cn(2))
    # to the VCA input
    if abs(iin[1]-y)<0.01: s.wire(node,iin)
    else: s.wire(node,(iin[0]-5.08,y),(iin[0]-5.08,iin[1]),iin)
    # I-V converter (inverting), feedback below
    yv=y; X1=205.74
    a=OA("NE5532",iv[0],iv[1],X1,yv-2.54,"SX-IC-004")
    if abs(iout[1]-yv)<0.01: s.wire(iout,a(iv[2][0]))
    else: s.wire(iout,(iout[0]+2.54,iout[1]),(iout[0]+2.54,yv),a(iv[2][0]))
    s.wire(a(iv[2][1]),lt(a(iv[2][1]),2.54),up(lt(a(iv[2][1]),2.54),2.54)); gnd(up(lt(a(iv[2][1]),2.54),2.54),180)
    nfb=(X1-10.16,yv); out=(X1+10.16,yv-2.54)
    s.wire(a(iv[2][2]),out)
    rf=R(rr(203),"10k","SX-R-002",X1,yv+10.16); cf=C(c(203),"100p C0G","SX-C-008",X1,yv+20.32)
    s.wire(nfb,(nfb[0],yv+20.32)); s.wire(nfb,(nfb[0],yv+10.16))   # split for junction
    s.wire((nfb[0],yv+10.16),rf(1)); s.wire((nfb[0],yv+20.32),cf(1))
    s.wire(rf(2),(out[0],yv+10.16)); s.wire(cf(2),(out[0],yv+20.32))
    s.wire((out[0],yv+20.32),(out[0],yv+10.16)); s.wire((out[0],yv+10.16),out)
    # polarity inverter
    X2=246.38; yi=yv-2.54
    ri2=R(rr(204),"10k","SX-R-002",228.6,yi)
    s.wire(out,ri2(1))
    b=OA("NE5532",inv[0],inv[1],X2,yi-2.54,"SX-IC-004")
    n2=(X2-10.16,yi); s.wire(ri2(2),n2,b(inv[2][0]))
    s.wire(b(inv[2][1]),lt(b(inv[2][1]),2.54),up(lt(b(inv[2][1]),2.54),2.54)); gnd(up(lt(b(inv[2][1]),2.54),2.54),180)
    o2=(X2+10.16,yi-2.54); s.wire(b(inv[2][2]),o2)
    rf2=R(rr(205),"10k","SX-R-002",X2,yi+10.16)
    s.wire(n2,(n2[0],yi+10.16),rf2(1)); s.wire(rf2(2),(o2[0],yi+10.16),o2)
    s.wire(o2,(279.4,o2[1])); s.label(f"{Pn}_POSTFADE",(279.4,o2[1]),0,"hierarchical","output")
    s.tp("TP203" if Pn=="L" else "TP204",f"{Pn}_POSTFADE",(271.78,o2[1]),"down")
audio("L",0,v(2)[1],v(2),v(4),("U202",1,(2,3,1)),("U203",1,(2,3,1)),True)
audio("R",50,147.32,v(9),v(7),("U92022",2,(6,5,7)),("U92032",2,(6,5,7)),False)

# ------------------------------------------------------------- fader law
fv=s.place("Device","R_Potentiometer_MountingPin","RV201","10k lin FADER",45.72,210.82,0,fp="Potentiometer_THT:Potentiometer_Bourns_PTA6043_Single_Slide",
           props=P("SX-POT-019",Manufacturer="Same Sky",MPN="PTNS2-6015M-B10",Supplier="Mouser",SupplierPN="179-PTNS2-6015M-B10",Note="Pin 1 = bottom of travel (datasheet: output rises from terminal 1). Prototype part, 10,000 cycles: a longer-life fader on the same holes for the product (decisions 252, 253)"))
s.wire(fv(1),up(fv(1),5.08)); s.power("-15V",up(fv(1),5.08),180)
s.wire(fv(3),dn(fv(3),5.08)); gnd(dn(fv(3),5.08))
# fader frame tabs (MP) to AGND through bridged solder jumper JP201, cut for a metal panel (decision 210)
yf=fv("MP")[1]+20.32; s.wire(fv("MP"),lt(fv("MP"),2.54),(fv("MP")[0]-2.54,yf))
jf=s.place("Jumper","SolderJumper_2_Bridged","JP201","FRAME",fv("MP")[0]+2.54,yf,0,fp="Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm",props=P("none (PCB solder jumper)",Note="Fader frame to AGND (decision 210)"))
s.wire((fv("MP")[0]-2.54,yf),jf(1)); s.wire(jf(2),rt(jf(2),2.54),dn(rt(jf(2),2.54),2.54)); gnd(dn(rt(jf(2),2.54),2.54))
bu=OA("OPA2171","U204",1,68.58,213.36,"SX-IC-021")
s.wire(fv(2),bu(3))
VBX=96.52; bo=(78.74,213.36)
s.wire(bu(1),bo,(VBX,213.36))
s.wire(bo,(78.74,220.98),(58.42,220.98),(58.42,bu(2)[1]),bu(2))
SUMX=241.3
# row 1: Ra from VB, row 2: Rc from +15 V
ra=R("R207","100k","SX-R-007",165.1,190.5); ra2=R("R223","13k","SX-R-011",180.34,190.5)   # E24 pair, 113k (decision 140)
s.wire((VBX,190.5),ra(1)); s.wire(ra(2),ra2(1)); s.wire(ra2(2),(SUMX,190.5))
rc=R("R208","300k","SX-R-096",165.1,200.66); rc2=R("R224","150k","SX-R-098",180.34,200.66)   # E24 pair, 450k
s.wire((152.4,200.66),rc(1)); s.power("+15V",(152.4,200.66)); s.wire(rc(2),rc2(1)); s.wire(rc2(2),(SUMX,200.66))
# superdiode breakpoints
def superdiode(y,rp,rq,rqval,rqpn,opa,unit,pins,d,rs,rsval,rspn,rq2=None):
    a=R(rp,"100k","SX-R-007",106.68,y); s.wire((VBX,y),a(1))
    nd=(114.3,y); s.wire(a(2),nd)
    q=R(rq,rqval,rqpn,114.3,y-10.16,0); s.wire(nd,q(2))
    if rq2:   # second part of an E24 pair above the first
        q2=R(rq2[0],rq2[1],rq2[2],114.3,y-20.32,0); s.wire(q(1),q2(2)); q=q2
    s.wire(q(1),up(q(1),1.27)); s.power("+15V",up(q(1),1.27))
    o=OA("TL072",opa,unit,129.54,y+2.54,"SX-IC-007")
    s.wire(nd,o(pins[0]))
    dd=s.place("Device","D",d,"1N4148W",144.78,y+2.54,0,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003"))
    s.wire(o(pins[2]),dd(1)); k=(152.4,y+2.54); s.wire(dd(2),k)
    s.wire(k,(k[0],y+10.16),(119.38,y+10.16),(119.38,o(pins[1])[1]),o(pins[1]))
    r=R(rs,rsval,rspn,200.66,y+2.54); s.wire(k,r(1)); s.wire(r(2),(SUMX,y+2.54))
    return y+2.54
superdiode(231.14,"R209","R210","220k","SX-R-103","U92052",2,(5,6,7),"D201","R211","62k","SX-R-102")
superdiode(264.16,"R212","R213","100k","SX-R-007","U205",1,(3,2,1),"D202","R214","9k1","SX-R-095",("R225","24k","SX-R-031"))
s.wire((VBX,190.5),(VBX,213.36)); s.wire((VBX,213.36),(VBX,231.14)); s.wire((VBX,231.14),(VBX,264.16))
# duck and mute inputs
rd=R("R217","30k","SX-R-050",220.98,279.4,Note="SC_ENV into the virtual earth: 0.333 V/V, 10 dB of ducking per -1 V (decisions 97, 153)")
s.wire((208.28,279.4),rd(1)); s.label("DUCK_V",(208.28,279.4),180); s.wire(rd(2),(SUMX,279.4))
rm=R("R216","33k","SX-R-006",220.98,289.56); s.wire((208.28,289.56),rm(1)); s.label("MUTE_V",(208.28,289.56),180); s.wire(rm(2),(SUMX,289.56))
# summing junction bus (split at every tap so each joint gets a junction)
taps=sorted({172.72,182.88,190.5,200.66,218.44,233.68,266.7,279.4,289.56})
for y1,y2 in zip(taps,taps[1:]): s.wire((SUMX,y1),(SUMX,y2))
su=OA("OPA2171","U92042",2,256.54,215.9,"SX-IC-021")
s.wire((SUMX,218.44),su(6))
s.wire(su(5),lt(su(5),2.54),up(lt(su(5),2.54),2.54)); gnd(up(lt(su(5),2.54),2.54),180)
so=(266.7,215.9); s.wire(su(7),so,(279.4,215.9)); s.label("VC",(279.4,215.9),0)
s.tp("TP201","VC",(274.32,215.9),"down")
s.tp("TP202","VB",(88.9,213.36),"up")
rf=R("R215","10k","SX-R-002",254.0,182.88); cf=C("C224","1u","SX-C-010",254.0,172.72,Note="10 ms control smoothing: fader wiper noise and click-free mute ramp")
s.wire((SUMX,182.88),rf(1)); s.wire((SUMX,172.72),cf(1)); s.wire(rf(2),(so[0],182.88)); s.wire(cf(2),(so[0],172.72))
s.wire((so[0],172.72),(so[0],182.88)); s.wire((so[0],182.88),so)

# ------------------------------------------------------------- BALANCE (decision 227)
# DC only: the buffered wiper voltage and its inverse each push one VCA control pin up (cut) through a diode; the
# diode drop leaves both sides at VC around the centre detent. Values: simulation/level/balance.py
XP,YP=330.2,152.4
bp=s.place("Device","R_Potentiometer_MountingPin","RV202","100k lin BALANCE",XP,YP,0,fp="syntsamix:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_MP",
           props=P("SX-POT-018",Manufacturer="Alpha",Supplier="Thonk",SupplierPN="POT_SPECIAL__T18-SHAFT__CENTRE-DET_B100K",Note="Centre detent; clockwise end (pin 3) cuts the left side. Measure before soldering: wiper at 46 to 54 % at the detent (decision 227)"))
na=(XP,YP-12.7); nb=(XP,YP+12.7)
s.wire(bp(1),na); s.wire(bp(3),nb)
r228=R("R228","22k","SX-R-047",XP,na[1]-7.62,0); s.wire(r228(2),na); s.wire(r228(1),up(r228(1))); s.power("-15V",up(r228(1)),180)
r226=R("R226","22k","SX-R-047",XP,nb[1]+7.62,0); s.wire(nb,r226(1)); s.wire(r226(2),dn(r226(2),7.62)); s.power("+15V",dn(r226(2),7.62),180)
for ref,nd in (("R229",na),("R227",nb)):
    q=R(ref,"13k","SX-R-011",XP+12.7,nd[1]); s.wire(nd,q(1)); s.wire(q(2),rt(q(2)),dn(rt(q(2)))); gnd(dn(rt(q(2))))
ym=YP+43.18; s.wire(bp("MP"),lt(bp("MP")),(bp("MP")[0]-2.54,ym))
jb=s.place("Jumper","SolderJumper_2_Bridged","JP202","FRAME",bp("MP")[0]+2.54,ym,0,fp="Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm",props=P("none (PCB solder jumper)",Note="Pot frame to AGND (decision 210)"))
s.wire((bp("MP")[0]-2.54,ym),jb(1)); s.wire(jb(2),rt(jb(2)),dn(rt(jb(2)))); gnd(dn(rt(jb(2))))
nw=(358.14,YP); s.wire(bp(2),nw)
r230=R("R230","5k6","SX-R-119",nw[0],YP+7.62,0); s.wire(nw,r230(1)); gnd(r230(2))
r231=R("R231","47k","SX-R-032",367.03,YP); s.wire(nw,r231(1))
nt=(375.92,YP); s.wire(r231(2),nt)
c236=C("C236","220n","SX-C-014",nt[0],YP+7.62,0); s.wire(nt,c236(1)); gnd(c236(2))
ba=OA("TL072","U206",1,398.78,YP+2.54,"SX-IC-007"); s.wire(nt,ba(3))
nf=(388.62,YP+17.78); s.wire(ba(2),(nf[0],ba(2)[1]),nf); oa=(411.48,ba(1)[1]); s.wire(ba(1),oa)
r232=R("R232","36k","SX-R-097",398.78,nf[1]); s.wire(nf,r232(1)); s.wire(r232(2),(oa[0],nf[1]),oa)
r233=R("R233","10k","SX-R-002",nf[0],nf[1]+7.62,0); s.wire(nf,r233(1)); gnd(r233(2))
s.wire(oa,rt(oa,7.62)); s.label("BAL_P",rt(oa,7.62),0)
YI=YP+55.88
bi=OA("TL072","U92062",2,398.78,YI,"SX-IC-007"); s.wire(bi(5),lt(bi(5)),up(lt(bi(5)))); gnd(up(lt(bi(5))),180)
ni=(386.08,bi(6)[1]); s.wire(ni,bi(6))
r234=R("R234","33k","SX-R-006",375.92,ni[1]); s.wire(r234(2),ni); s.wire(r234(1),lt(r234(1),5.08)); s.label("BAL_P",lt(r234(1),5.08),180)
oi=(411.48,bi(7)[1]); s.wire(bi(7),oi)
r235=R("R235","33k","SX-R-006",398.78,ni[1]+12.7); s.wire(ni,(ni[0],ni[1]+12.7),r235(1)); s.wire(r235(2),(oi[0],ni[1]+12.7),oi)
s.wire(oi,rt(oi,7.62)); s.label("BAL_N",rt(oi,7.62),0)
def balance_side(Pn,src,o,d,opa,unit,pins,tp,y):
    rr=lambda n:f"R{n+o}"
    dd=s.place("Device","D",d,"1N4148W",452.12,y,180,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003"))
    s.wire(dd(2),lt(dd(2),5.08)); s.label(src,lt(dd(2),5.08),180)
    nk=(462.28,y); s.wire(dd(1),nk)
    rg=R(rr(236),"3k3","SX-R-123",nk[0],y+7.62,0); s.wire(nk,rg(1)); gnd(rg(2))
    rk=R(rr(237),"24k","SX-R-031",472.44,y); s.wire(nk,rk(1)); np=(482.6,y); s.wire(rk(2),np)
    ra=R(rr(238),"10k","SX-R-002",472.44,y-15.24); s.wire(ra(1),lt(ra(1),5.08)); s.label("VC",lt(ra(1),5.08),180); s.wire(ra(2),(np[0],y-15.24),np)
    a=OA("OPA2171",opa,unit,502.92,y+2.54,"SX-IC-021"); s.wire(np,a(pins[0]))
    nn=(492.76,y+17.78); s.wire(a(pins[1]),(nn[0],a(pins[1])[1]),nn)
    out=(515.62,a(pins[2])[1]); s.wire(a(pins[2]),out)
    rf=R(rr(239),"10k","SX-R-002",502.92,nn[1]); s.wire(nn,rf(1)); s.wire(rf(2),(out[0],nn[1]),out)
    r1=R(rr(240),"24k","SX-R-031",nn[0],nn[1]+7.62,0); r2=R(rr(241),"3k3","SX-R-123",nn[0],nn[1]+17.78,0)
    s.wire(nn,r1(1)); s.wire(r1(2),r2(1)); gnd(r2(2))
    t=rt(out,7.62); s.wire(out,t); s.wire(t,rt(t,7.62)); s.label(f"VC_{Pn}",rt(t,7.62),0); s.tp(tp,f"VC_{Pn}",t,"down")
balance_side("L","BAL_P",0,"D205","U207",1,(3,2,1),"TP206",YP-2.54)
balance_side("R","BAL_N",50,"D206","U92072",2,(5,6,7),"TP207",YP+60.96)

# ------------------------------------------------------------- buttons
# decision 142: pole 1 switches the control voltage (pressed 2-3: source into R216/R217); the summer's 10 ms smoothing ramps it.
# Pin 1 stays open and a 100k holds the resistor end at AGND when released: no contact sequence can short the source to ground.
def button(name,sw,led,rl,rp,x,y,src):
    b=s.place("Switch","SW_Push_DPDT",sw,f"{name} (latching)",x,y,0,fp="syntsamix:SW_Latching_8.5x8.5mm_CW_GPBS850L",props=P("SX-SW-001",Manufacturer="CW Industries",MPN="GPBS850L",Supplier="Electrokit",SupplierPN="41012905"))
    n=lt(b(2),5.08); s.wire(b(2),n,lt(b(2),12.7)); s.label(f"{name}_V",lt(b(2),12.7),180)
    rh=R(rp,"100k","SX-R-007",n[0],n[1]-3.81,0); s.wire(n,rh(2)); t=up(rh(1),2.54); s.wire(rh(1),t,lt(t,5.08)); gnd(lt(t,5.08))   # ground beside the resistor
    s.wire(b(5),lt(b(5),5.08)); pgnd(lt(b(5),5.08))
    if src=="-15V":
        s.wire(b(3),rt(b(3),7.62)); s.power("-15V",rt(b(3),7.62))
    else:
        s.wire(b(3),rt(b(3),17.78)); s.label("SC_ENV",rt(b(3),17.78),0,"hierarchical","input")
        s.tp("TP205","SC_ENV",rt(b(3),12.7),"up")
    ld=s.place("Device","LED",led,f"{name} LED",b(6)[0]+22.86,b(6)[1],0,fp="LED_SMD:LED_0805_2012Metric",props=LEDPN[name])
    s.wire(b(6),ld(1))
    r=R(rl,"12k","SX-R-008",ld(2)[0]+8.89,b(6)[1],270); s.wire(ld(2),r(2)); s.wire(r(1),rt(r(1),3.81)); s.power("+15V",rt(r(1),3.81),270)
    return b
LEDPN={"MUTE":P("SX-D-015",Manufacturer="Foshan NationStar",MPN="NCD0805R1",Supplier="LCSC",SupplierPN="C84256"),"DUCK":P("SX-D-011",Manufacturer="Hubei KENTO",MPN="KT-0805G",Supplier="LCSC",SupplierPN="C2297")}   # button LED colours (user, 2026-10-09)
b1=button("MUTE","SW201","D203","R219","R220",60.96,358.14,"-15V")
b2=button("DUCK","SW202","D204","R221","R222",157.48,358.14,"SC_ENV")
NOCONNECT=[b1(1),b1(4),b2(1),b2(4)]

# ------------------------------------------------------------- supplies and decoupling
x=210.82
for t,part in (("U92023","NE5532"),("U92033","NE5532"),("U92043","OPA2171"),("U92053","TL072"),("U92063","TL072"),("U92073","OPA2171")):
    u=s.place("Amplifier_Operational",SYM.get(part,part),t,part,x,358.14,0,3,SO8,P({"NE5532":"SX-IC-004","TL072":"SX-IC-007","OPA2171":"SX-IC-021"}[part],**{**TI,**MPN.get(part,{})}))
    s.wire(u(8),up(u(8),5.08)); s.power("+15V",up(u(8),5.08))
    s.wire(u(4),dn(u(4),5.08)); s.power("-15V",dn(u(4),5.08))
    x+=15.24
x=320.04
for k in (225,227,229,231,233,237,239):   # C235, C236 are used above
    cp=C(f"C{k}","100n","SX-C-002",x,345.44,0); s.power("+15V",cp(1)); gnd(cp(2))
    cn=C(f"C{k+1}","100n","SX-C-002",x,373.38,0); s.wire(cn(1),up(cn(1),2.54)); s.power("-15V",up(cn(1),2.54),180); gnd(cn(2))
    x+=12.7

HERE=os.path.dirname(os.path.abspath(__file__)); CARD=os.path.dirname(HERE)+'/'
T=os.path.join(HERE,'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump([["kicad_set_project",{"project_dir":CARD.rstrip('/'),"sch_file":CARD+'level.kicad_sch'}],["sch_build_circuit",s.build_args()]],open(T+'calls_level_wired.json','w'))
json.dump({"no_connect":NOCONNECT},open(T+'level_wired_extra.json','w'))
print(len(s.symbols),"symbols",len(s.wires),"wires",len(s.labels),"labels",len(s.powers),"power symbols")
