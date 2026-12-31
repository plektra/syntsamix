# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Filter sheet, drawn with real wires.

Same parts, references and connections as filter_build.py, which stays the
reference netlist (check_netlist.py filter.json). Per side (L top, R middle):
drive stage on the left, LM13700 Q VCA and its compensation jumper above the
SSI2144, cutoff network below-left of it, ladder capacitors beside their pin
pairs, then the I-V and make-up stages and the DG413 bypass on the right.
The shared cutoff summer, resonance pot, bypass button and supplies sit in
the bottom band.
"""
import json,os
from schlayout import Sheet
R0805="Resistor_SMD:R_0805_2012Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
SO8="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"; SO16="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"   # decision 111: SMD bipolar, 5.4 mm tall
CP10="Capacitor_SMD:CP_Elec_5x5.4"   # decision 160: two 10 µF electrolytics back to back (− to −) per coupling position
B2B={"Manufacturer":"ROQANG","MPN":"RVT1V100M0505","Supplier":"LCSC","SupplierPN":"C72486"}   # SX-C-024
TRIM="Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical"
TI={"Manufacturer":"Texas Instruments"}; VI={"Manufacturer":"Vishay"}
ST={"Manufacturer":"STMicroelectronics","MPN":"TL072CDT","Supplier":"LCSC","SupplierPN":"C6961"}   # SX-IC-007, JLCPCB basic (decision 137)
PROV="Provisional: set from the SSI2144 breadboard (simulation/filter/BREADBOARD.md)"
s=Sheet()
P=lambda pn,**k: {"ProjectPN":pn,**k}
def R(ref,val,pn,x,y,rot=90,fp=R0805,**k): return s.place("Device","R",ref,val,x,y,rot,fp=fp,props=P(pn,**k))
def C(ref,val,pn,x,y,rot=90,fp=C0805,**k): return s.place("Device","C",ref,val,x,y,rot,fp=fp,props=P(pn,**k))
def CP(ref,x,y,rot=90): return s.place("Device","C_Polarized",ref,"10u 35V",x,y,rot,fp=CP10,props=P("SX-C-024",**B2B))
B2B47={"Manufacturer":"ROQANG","MPN":"RVE1V470M0505","Supplier":"LCSC","SupplierPN":"C41435082"}   # SX-C-032: 47 uF pairs where the load is 10k or less (decision 249)
def CP47(ref,x,y,rot=90): return s.place("Device","C_Polarized",ref,"47u 35V",x,y,rot,fp=CP10,props=P("SX-C-032",**B2B47))
def OA(part,ref,unit,x,y,pn,fp=SO8,props=TI): return s.place("Amplifier_Operational",part,ref,part,x,y,0,unit,fp,P(pn,**(ST if pn=="SX-IC-007" else props)))
def gnd(at,rot=0): s.power("GNDA",at,rot)
def pgnd(at,rot=0): s.power("GNDPWR",at,rot)
def up(p,d=2.54): return (p[0],p[1]-d)
def dn(p,d=2.54): return (p[0],p[1]+d)
def lt(p,d=2.54): return (p[0]-d,p[1])
def rt(p,d=2.54): return (p[0]+d,p[1])
NOCONNECT=[]

def side(Pn,o,y0,ssi,ota,pre,iv,post,dg_dry,dg_filt):
    rr=lambda n:f"R{n+o}"; cc=lambda n:f"C{n+o}"
    # ---- input and drive stage
    yi=y0-10.16
    s.wire((25.4,yi),(31.75,yi)); s.label(f"{Pn}_PREFILT",(25.4,yi),180,"hierarchical","input")
    ci=CP47(cc(101),35.56,yi); cj=CP47(cc(108),45.72,yi,270); s.wire(ci(2),cj(2))   # back to back (decision 160)
    fac=(50.8,yi); s.wire(cj(1),fac)
    s.wire(fac,(fac[0],yi-10.16)); s.label(f"{Pn}_FAC",(fac[0],yi-10.16),90,"hierarchical","output")   # also the HPF sheet's input (decision 217)
    r1=R(rr(101),"10k","SX-R-002",58.42,yi); s.wire(fac,r1(1))
    ps=(76.2,yi); s.wire(r1(2),ps)
    a=OA("NE5532",pre[0],pre[1],91.44,y0-12.7,"SX-IC-004")
    s.wire(ps,a(pre[2][0]))
    s.wire(a(pre[2][1]),lt(a(pre[2][1])),up(lt(a(pre[2][1])))); gnd(up(lt(a(pre[2][1]))),180)
    FX=109.22; s.wire(a(pre[2][2]),(101.6,y0-12.7)); s.wire((101.6,y0-12.7),(FX,y0-12.7))
    r2=R(rr(102),"10k","SX-R-002",88.9,y0-2.54)
    s.wire(ps,(ps[0],y0-2.54)); s.wire((ps[0],y0-2.54),r2(1)); s.wire(r2(2),(101.6,y0-2.54),(101.6,y0-12.7))
    r3=R(rr(103),"16k","SX-R-005",85.09,y0+12.7)
    s.wire((ps[0],y0-2.54),(ps[0],y0+12.7),r3(1))
    jp=s.place("Connector_Generic","Conn_02x02_Odd_Even",f"JP{101+o}","DRIVE: fit both = MEDIUM",99.06,y0+12.7,0,
               fp="Connector_PinHeader_2.54mm:PinHeader_2x02_P2.54mm_Vertical",props=P("SX-CONN-004"))
    s.wire(r3(2),jp(1)); s.wire(jp(2),(FX,y0+12.7))
    s.wire(jp(3),(88.9,y0+15.24)); s.label(f"{Pn}_PGN",(88.9,y0+15.24),180)
    s.wire(jp(4),dn(jp(4),5.08)); gnd(dn(jp(4),5.08))
    # FIN bus: pre-stage output, drive jumper, R104 tap, compensation taps on top
    for y1,y2 in ((y0-20.32,y0-12.7),(y0-12.7,y0-7.62),(y0-7.62,y0+12.7)): s.wire((FX,y1),(FX,y2))
    r4=R(rr(104),"18k","SX-R-092",124.46,y0-7.62); s.wire((FX,y0-7.62),r4(1))
    sin=(134.62,y0-7.62); s.wire(r4(2),sin)
    r5=R(rr(105),"200","SX-R-010",sin[0],y0-3.81,0); s.wire(sin,r5(1)); gnd(r5(2))
    # ---- SSI2144
    XS=180.34
    u=s.place("syntsamix","SSI2144",ssi,"SSI2144",XS,y0,0,fp="Package_SO:QSOP-16_3.9x4.9mm_P0.635mm",
              props=P("SX-IC-001",Assembly="hand (decision 155)",Manufacturer="Sound Semiconductor",MPN="SSI2144SS-TU",Supplier="Electrokit",SupplierPN="41019301"))
    s.wire(sin,u(1))
    s.wire(u(16),up(u(16),5.08)); s.power("+15V",up(u(16),5.08))
    s.wire(u(8),dn(u(8),5.08)); s.power("-15V",dn(u(8),5.08))
    s.wire(u(9),dn(u(9),2.54),rt(dn(u(9),2.54),5.08)); gnd(rt(dn(u(9),2.54),5.08))
    for (pa,pb,ref,val,pn) in ((13,12,cc(102),"6n8 C0G","SX-C-006"),(11,10,cc(103),"6n8 C0G","SX-C-006"),
                               (6,7,cc(104),"6n8 C0G","SX-C-006"),(4,5,cc(105),"560p C0G","SX-C-007")):
        c=C(ref,val,pn,XS+17.78,(u(pa)[1]+u(pb)[1])/2,0)
        s.wire(u(pa),c(1)); s.wire(u(pb),c(2))
    # SIG IN- : 200R to ground (upwards) and the Q VCA output
    sn=(162.56,y0-15.24); s.wire(sn,u(2))
    r6=R(rr(106),"200","SX-R-010",sn[0],y0-19.05,0); s.wire(sn,r6(2)); gnd(r6(1),180)
    # cutoff: FREQ pin network
    fq=u(15); n1=(162.56,fq[1]); n2=(152.4,fq[1])
    s.wire(fq,n1); s.wire(n1,n2)
    r8=R(rr(108),"820","SX-R-100",n1[0],fq[1]+3.81,0,Note="Plain 820R: temperature compensation moved to the backlog (decision 141); with R122/R172 180R = 1k; fit a TFPT here to restore it")
    s.wire(n1,r8(1))
    # FREQ leg 820R + 180R = 1k (decision 130 topology; tempco part to the backlog, decision 141)
    tc=(157.48,r8(2)[1]); s.wire(r8(2),tc)
    r22=R(rr(122),"180","SX-R-090",tc[0],tc[1]+3.81,0,Note="With R108/R158 820R = 1k FREQ leg (decision 141)"); gnd(r22(2))
    r9=R(rr(109),"1M","SX-R-060",n2[0],fq[1]+3.81,0); s.wire(n2,r9(1))
    tv=s.place("Device","R_Potentiometer_Trim",f"RV{101+o}","50k OFFSET",144.78,fq[1]+11.43,0,fp=TRIM,props=P("SX-TRIM-002",Manufacturer="BOCHEN",MPN="3296W-1-503",Supplier="LCSC",SupplierPN="C118911"))
    s.wire(r9(2),(n2[0],tv(2)[1]),tv(2))
    s.wire(tv(1),up(tv(1),2.54)); s.power("+15V",up(tv(1),2.54))
    s.wire(tv(3),dn(tv(3),2.54)); s.power("-15V",dn(tv(3),2.54))
    r10=R(rr(110),"91k","SX-R-121",140.97,fq[1]); s.wire(r10(2),n2); s.wire(r10(1),lt(r10(1),5.08)); s.label("FLAD",lt(r10(1),5.08),180)
    # Q pin: 13k to ground (Q is set by the external Q VCA)
    qp=u(14); s.wire(qp,(167.64-5.08,qp[1]))
    r7=R(rr(107),"13k","SX-R-011",162.56,qp[1]+3.81,0); gnd(r7(2))
    # ---- Q VCA (LM13700 half) above-left of the chip
    XO,YO=147.32,y0-38.1
    q=OA("LM13700",ota[0],ota[1],XO,YO,"SX-IC-006",SO16)
    pm,pp,pb,po,pi=ota[2]
    NOCONNECT.append(q(pb))
    s.wire(q(po),(160.02,YO),(160.02,sn[1]),sn)
    s.wire(q(pi),rt(q(pi))); r20=R(rr(120),"36k","SX-R-097",q(pi)[0]+2.54,q(pi)[1]+7.62,0,Note=PROV)
    s.wire(rt(q(pi)),r20(1)); s.wire(r20(2),dn(r20(2),2.54)); s.label("QW",dn(r20(2),2.54),270)
    # resonance limit (decision 200): R123/R173 join R120/R170 through JP182 (QLIM to QW)
    r23=R(rr(123),"30k","SX-R-050",167.64,q(pi)[1]+3.81,0,Note="Resonance limit, in parallel with R120/R170 when JP182 is fitted (decision 200). "+PROV)
    s.wire(rt(q(pi)),r23(1)); s.wire(r23(2),dn(r23(2),2.54)); s.label("QLIM",dn(r23(2),2.54),270)
    qs=(106.68,q(pm)[1]); s.wire(q(pm),(134.62,qs[1])); s.wire((134.62,qs[1]),(127.0,qs[1])); s.wire((127.0,qs[1]),(121.92,qs[1])); s.wire((121.92,qs[1]),qs)
    s.wire((127.0,qs[1]),(127.0,qs[1]+10.16)); s.label(f"{Pn}_QSUM",(127.0,qs[1]+10.16),270)   # to the L/R link R194 (decision 200)
    r17=R(rr(117),"18k","SX-R-092",134.62,qs[1]-3.81,0); s.wire(r17(2),(134.62,qs[1])); s.wire(r17(1),up(r17(1),2.54)); s.label(f"{Pn}_IV",up(r17(1),2.54),90)
    r16=R(rr(116),"560","SX-R-094",121.92,qs[1]-3.81,0); s.wire(r16(2),(121.92,qs[1])); gnd(r16(1),180)
    s.wire(q(pp),(134.62,q(pp)[1])); r15=R(rr(115),"560","SX-R-094",134.62,q(pp)[1]+3.81,0); s.wire((134.62,q(pp)[1]),r15(1)); gnd(r15(2))
    jq=s.place("Connector_Generic","Conn_01x03",f"JP{102+o}","Q COMP: 1-2 HALF, 2-3 FULL",101.6,qs[1],180,
               fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",props=P("SX-CONN-005",Note="Open = no bass compensation"))
    # jq pin 2 sits on qs; pin 1 (half) below, pin 3 (full) above
    r18=R(rr(118),"51k","SX-R-093",114.3,y0-30.48,0,Note="Half compensation (default)")
    s.wire(jq(1),(114.3,jq(1)[1]),r18(1)); s.wire(r18(2),(114.3,y0-20.32),(FX,y0-20.32))
    r19=R(rr(119),"18k","SX-R-092",jq(3)[0],jq(3)[1]-5.08,0,Note="Full compensation")
    s.wire(jq(3),r19(2)); s.wire(r19(1),up(r19(1),2.54),(93.98,r19(1)[1]-2.54),(93.98,y0-20.32),(FX,y0-20.32))
    # ---- I-V converter (inverting), feedback below
    out=u(3); XI=233.68
    b=OA("NE5532",iv[0],iv[1],XI,out[1]-2.54,"SX-IC-004")
    nf=(220.98,out[1]); s.wire(out,nf); s.wire(nf,b(iv[2][0]))
    s.wire(b(iv[2][1]),lt(b(iv[2][1])),up(lt(b(iv[2][1])))); gnd(up(lt(b(iv[2][1]))),180)
    ivn=(243.84,out[1]-2.54); s.wire(b(iv[2][2]),ivn)
    rf=R(rr(111),"8k2","SX-R-105",XI-1.27,out[1]+10.16,Note="Output scale for the hot drive default (decision 219)"); cf=C(cc(106),"100p C0G","SX-C-008",XI-1.27,out[1]+20.32)
    s.wire(nf,(nf[0],out[1]+10.16)); s.wire((nf[0],out[1]+10.16),(nf[0],out[1]+20.32))
    s.wire((nf[0],out[1]+10.16),rf(1)); s.wire((nf[0],out[1]+20.32),cf(1))
    s.wire(rf(2),(ivn[0],out[1]+10.16)); s.wire(cf(2),(ivn[0],out[1]+20.32))
    s.wire((ivn[0],out[1]+20.32),(ivn[0],out[1]+10.16)); s.wire((ivn[0],out[1]+10.16),ivn)
    s.wire(ivn,(ivn[0],ivn[1]-12.7)); s.label(f"{Pn}_IV",(ivn[0],ivn[1]-12.7),90)
    # ---- coupling and make-up stage (non-inverting)
    c7=CP(cc(107),250.19,ivn[1]); s.wire(ivn,c7(1))
    c9=CP(cc(109),260.35,ivn[1],270); s.wire(c7(2),c9(2))   # back to back (decision 160)
    pa=(264.16,ivn[1])   # C109 pin 1 sits on the node
    r12=R(rr(112),"100k","SX-R-007",pa[0],ivn[1]+8.89,0); s.wire(pa,r12(1)); gnd(r12(2))   # clear of C109 text
    m=OA("NE5532",post[0],post[1],281.94,ivn[1]+2.54,"SX-IC-004")
    s.wire(pa,m(post[2][0]))
    fo=(292.1,ivn[1]+2.54); s.wire(m(post[2][2]),fo)
    pf=(271.78,ivn[1]+12.7)
    s.wire(m(post[2][1]),lt(m(post[2][1])),(271.78,pf[1]))
    r13=R(rr(113),"6k2","SX-R-091",281.94,pf[1]); s.wire(pf,r13(1)); s.wire(r13(2),(fo[0],pf[1]),fo)
    r14=R(rr(114),"10k","SX-R-002",pf[0],pf[1]+7.62,0); s.wire(pf,r14(1)); s.wire(r14(2),dn(r14(2),2.54)); s.label(f"{Pn}_PGN",dn(r14(2),2.54),270)
    # ---- bypass: DG413, pressed = dry signal
    XD=320.04; pnode=(332.74,fo[1])
    for (ref,unit,rot,pin_in,pin_s,pin_d,src,ys) in (dg_filt+(f"{Pn}_FILT",fo[1]),dg_dry+(f"{Pn}_FAC",fo[1]-15.24)):
        d=s.place("Analog_Switch","DG413xY",ref,"DG413DY",XD,ys,rot,unit,SO16,P("SX-IC-005",**VI))
        if src.endswith("FILT"):   # the wet path runs through the HPF sheet's LPF / HPF select U620 (decision 217)
            s.wire(fo,up(fo,5.08)); s.label(src,up(fo,5.08),90,"hierarchical","output")
            s.wire(d(pin_s),lt(d(pin_s),2.54)); s.label(f"{Pn}_FSEL",lt(d(pin_s),2.54),180,"hierarchical","input")
        else: s.wire(d(pin_s),lt(d(pin_s),7.62)); s.label(src,lt(d(pin_s),7.62),180)
        s.wire(d(pin_d),(pnode[0],ys))
        e=up(d(pin_in),2.54) if rot==180 else dn(d(pin_in),2.54)
        s.wire(d(pin_in),e); s.label("BYP_A",e,90 if rot==180 else 270)
    s.wire((pnode[0],fo[1]-15.24),pnode)
    rpd=R(rr(121),"100k","SX-R-007",pnode[0],pnode[1]+6.35,0); s.wire(pnode,rpd(1)); gnd(rpd(2))
    s.wire(pnode,(350.52,pnode[1])); s.label(f"{Pn}_POSTFILT",(350.52,pnode[1]),0,"hierarchical","output")
    s.tp(f"TP{101+o}",f"{Pn}_SIN",(147.32,sin[1]),"down")
    s.tp(f"TP{102+o}",f"{Pn}_IV",(ivn[0],ivn[1]-10.16),"left")   # above the op amp text; C107 sits to the right
    s.tp(f"TP{103+o}",f"{Pn}_POSTFILT",(342.9,pnode[1]),"up")

# DG413 units: L dry SW1 (pins 1 IN, 3 S, 2 D), L filtered SW2 (16, 14, 15); R dry SW4 (8, 6, 7), R filtered SW3 (9, 11, 10)
side("L",0,85.09,"U101",("U103",3,(4,3,2,5,1)),("U104",1,(2,3,1)),("U105",1,(2,3,1)),("U106",1,(3,2,1)),
     ("U108",1,180,1,3,2),("U91084",4,180,16,14,15))
side("R",50,205.74,"U102",("U91031",1,(13,14,15,12,16)),("U91042",2,(6,5,7)),("U91052",2,(6,5,7)),("U91062",2,(5,6,7)),
     ("U91082",2,0,8,6,7),("U91083",3,180,9,11,10))

# ------------------------------------------------------------- shared: cutoff summer
# Cutoff CV (decisions 165, 197, 198): CV IN jack on top, its tip through the CV AMT attenuator
# RV184 into the summer; the CUTOFF pot reaches SW182 (+KNOB) through R181: released (2-1) it
# goes to the jack's normal contact (CV ONLY: a plugged CV replaces the pot), pressed (2-3)
# through R188 to the summer (CV + POT, LED lit). The summer is clamped by D184/D185
# (BZT52C11 back to back); U107B makes CV OUT from FCV.
Y=300.0; DX=10.16   # summer moved right by DX for the jumper column
jk=s.place("Connector_Audio","AudioJack2_SwitchT","J181","CUTOFF CV IN 1 V/oct",35.56,Y,0,fp="Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles",props=P("SX-CONN-014",Manufacturer="Qingpu",MPN="PJ398SM",Supplier="Thonk",Note="3.5 mm Thonkiconn on the top panel with a 1 mm M6 washer (SX-MECH-004); 3 mm PCB hole under the barrel; normal contact TN to SW182 (decisions 165, 197)"))
FS=(71.12+DX,jk("T")[1])
r182=R("R182","100k","SX-R-007",66.04,FS[1]); s.wire(r182(2),FS)
POTMP="syntsamix:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_MP"   # frame legs numbered MP (decision 210)
ca=s.place("Device","R_Potentiometer_MountingPin","RV184","100k lin CV AMT",53.34,FS[1]-3.81,0,fp=POTMP,
           props=P("SX-POT-016",Manufacturer="Alpha",MPN="RD901F-40-15K-B100K",Note="Panel CV AMT (decision 197); clockwise end (pin 3) on the CV IN tip = 1 V/oct; order code to verify"))
# CV IN tip clamp D187 (decision 210): the system TVS to AGND, ahead of the attenuator and R182
tv=s.place("Device","D_TVS","D187","H24VND3BA",50.8,FS[1]+3.81,270,fp="Diode_SMD:D_SOD-323",props=P("SX-D-019",Manufacturer="hongjiacheng",MPN="H24VND3BA",Supplier="LCSC",SupplierPN="C20615815"))
s.wire(jk("T"),tv(1)); s.wire(tv(1),ca(3)); gnd(tv(2))
s.wire(ca(2),(58.42,ca(2)[1]),(58.42,r182(1)[1]),r182(1))
gt=ca(1)[1]-2.54; s.wire(ca(1),(ca(1)[0],gt),(60.96,gt)); gnd((60.96,gt))
s.wire((43.18,gt),(43.18,jk("S")[1]),jk("S")); gnd((43.18,gt),180)   # sleeve straight to AGND
s.wire(ca("MP"),(ca("MP")[0],gt-2.54)); s.label("RV184_FRAME",(ca("MP")[0],gt-2.54),90)
YJ=FS[1]+25.4
cp=s.place("Device","R_Potentiometer_MountingPin","RV181","50k lin CUTOFF",40.64,YJ,0,fp=POTMP,
           props=P("SX-POT-003",Manufacturer="Alpha",MPN="RD901F-40-15K-B50K",Supplier="Tayda",SupplierPN="A-4730",Note="Panel; clockwise end (pin 3) raises the cutoff"))
s.wire(cp("MP"),lt(cp("MP"),10.16)); s.label("RV181_FRAME",lt(cp("MP"),10.16),180)
s.wire(cp(1),up(cp(1),5.08)); s.power("-15V",up(cp(1),5.08),180)
s.wire(cp(3),dn(cp(3),5.08)); s.power("+15V",dn(cp(3),5.08),180)
r181=R("R181","100k","SX-R-007",49.53,YJ,Note="With R188 200k the pot leg is 300k in CV + POT; in CV ONLY with CV AMT at full the pot acts as through 300k (decision 197)"); s.wire(cp(2),r181(1))
kb=s.place("Switch","SW_Push_DPDT","SW182","+KNOB (latching)",60.96,YJ+5.08,0,fp="syntsamix:SW_Latching_8.5x8.5mm_CW_GPBS850L",
           props=P("SX-SW-001",Manufacturer="CW Industries",MPN="GPBS850L",Supplier="Electrokit",SupplierPN="41012905",Note="Cutoff mode (decisions 197, 198): released CV ONLY, pressed (lit) CV + POT"))
s.wire(r181(2),(r181(2)[0],kb(2)[1]),kb(2))
s.wire(jk("TN"),(45.72,jk("TN")[1]),(45.72,YJ-12.7),(69.85,YJ-12.7),(69.85,kb(1)[1]),kb(1))
YQ=kb(3)[1]
r188=R("R188","200k","SX-R-116",74.93,YQ); s.wire(kb(3),r188(1)); s.wire(r188(2),(FS[0],YQ))
s.wire(kb(5),lt(kb(5),2.54)); pgnd(lt(kb(5),2.54))
YL=YJ+25.4
kl=s.place("Device","LED","D186","+KNOB LED",58.42,YL,180,fp="LED_SMD:LED_0805_2012Metric",props=P("SX-D-017",Manufacturer="Hubei KENTO",MPN="KT-0805W",Supplier="LCSC",SupplierPN="C34499"))
s.wire(kb(6),(69.85,kb(6)[1]),(69.85,YL),kl(1))
r193=R("R193","12k","SX-R-008",45.72,YL); s.wire(kl(2),r193(2)); s.wire(r193(1),lt(r193(1),3.81)); s.power("+15V",lt(r193(1),3.81),90)
NOCONNECT.append(kb(4))
sm=OA("TL072","U107",1,86.36+DX,Y-2.54,"SX-IC-007")   # DC control stage: TL072 (power lever 1, 2026-10-09)
s.wire(FS,sm(2)); s.wire(sm(3),lt(sm(3)),up(lt(sm(3)))); gnd(up(lt(sm(3))),180)
fcv=(99.06+DX,sm(1)[1]); s.wire(sm(1),fcv); s.wire(fcv,(106.68+DX,fcv[1])); s.label("FCV",(106.68+DX,fcv[1]),0,"hierarchical","output")   # also the HPF sheet's cutoff control
# FCV clamp: D184/D185 BZT52C11 back to back across the summer, about +-10.4 to 12 V (decision 165)
YZ=FS[1]-17.78
z1=s.place("Device","D","D184","BZT52C11",88.9,YZ,0,fp="Diode_SMD:D_SOD-123",props=P("SX-D-018",Manufacturer="hongjiacheng",MPN="BZT52C11",Supplier="LCSC",SupplierPN="C19077409"))
z2=s.place("Device","D","D185","BZT52C11",101.6,YZ,180,fp="Diode_SMD:D_SOD-123",props=P("SX-D-018",Manufacturer="hongjiacheng",MPN="BZT52C11",Supplier="LCSC",SupplierPN="C19077409"))
s.wire(FS,(FS[0],YZ),z1(1)); s.wire(z1(2),z2(2)); s.wire(z2(1),(fcv[0],YZ),fcv)
# V/oct feedback: R183 + R187 (E24 pair), fixed 192k (decision 230)
YR=Y+38.1
s.wire(FS,(FS[0],Y+20.32)); s.wire((FS[0],Y+20.32),(FS[0],YQ)); s.wire((FS[0],YQ),(FS[0],YR))
r183=R("R183","180k","SX-R-122",78.74+DX,YR); r187=R("R187","12k","SX-R-008",88.9+DX,YR)
s.wire((FS[0],YR),r183(1)); s.wire(r183(2),r187(1)); s.wire(r187(2),(fcv[0],YR))
c181=C("C181","22p C0G","SX-C-004",85.09+DX,Y+20.32); s.wire((FS[0],Y+20.32),c181(1)); s.wire(c181(2),(fcv[0],Y+20.32))
for y1,y2 in ((fcv[1],Y+20.32),(Y+20.32,YR)): s.wire((fcv[0],y1),(fcv[0],y2))
# V/OCT trimmer (decision 230): rheostat from FCV to both ladders' R110 / R160, so it scales neither CV OUT nor the HPF
tr=s.place("Device","R_Potentiometer_Trim","RV182","10k V/OCT",93.98+DX,Y-30.48,90,fp=TRIM,props=P("SX-TRIM-003",Manufacturer="BOCHEN",MPN="3296W-1-103",Supplier="LCSC",SupplierPN="C118954",Note="Clockwise raises the V/oct scale (decision 230)"))
tn=lt(tr(1),3.81); s.wire(tr(1),tn); s.wire(tn,lt(tn,3.81)); s.label("FCV",lt(tn,3.81),180)
s.wire(tn,(tn[0],tr(2)[1]-1.27),(tr(2)[0],tr(2)[1]-1.27),tr(2))
s.wire(tr(3),rt(tr(3),5.08)); s.label("FLAD",rt(tr(3),5.08),0)
# CV OUT (decision 165): U107B inverts FCV by 53k/100k back to 1 V/oct into a 50k input (decision 230) of the channel's total cutoff control
sp=OA("TL072","U91072",2,86.36+DX,Y+55.88,"SX-IC-007")
s.wire(sp(5),lt(sp(5)),up(lt(sp(5)))); gnd(up(lt(sp(5))),180)
r189=R("R189","100k","SX-R-007",78.74,sp(6)[1]); s.wire(r189(1),lt(r189(1),2.54)); s.label("FCV",lt(r189(1),2.54),180)
nn=(sp(6)[0]-2.54,sp(6)[1]); s.wire(r189(2),nn,sp(6))
YF=sp(6)[1]+7.62
r190=R("R190","51k","SX-R-093",nn[0]+6.35,YF); r191=R("R191","2k","SX-R-003",nn[0]+16.51,YF)
s.wire(nn,(nn[0],YF),r190(1)); s.wire(r190(2),r191(1))
no=(sp(7)[0]+5.08,sp(7)[1]); s.wire(sp(7),no); s.wire(r191(2),(no[0],YF),no)
r192=R("R192","1k","SX-R-035",no[0]+7.62,no[1],Note="CV OUT series resistor: short-proof, isolates cable capacitance (decision 165)"); s.wire(no,r192(1))
# CV OUT clamps (decision 210): 1N4148W to +-15 V on the jack side of R192
xc=r192(2)[0]+5.08; yo=no[1]
# drawn horizontally on stubs so their text stays readable (diodes at 90/270 stack their fields)
dp=s.place("Device","D","D188","1N4148W",xc-3.81,yo-7.62,0,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003"))   # anode (2) on the stub
xm=xc+10.16
dm=s.place("Device","D","D189","1N4148W",xm+3.81,yo+7.62,0,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003"))   # cathode (1) on the stub
s.wire((xc,yo),dp(2)); s.wire(dp(1),lt(dp(1),2.54),up(lt(dp(1),2.54),2.54)); s.power("+15V",up(lt(dp(1),2.54),2.54))
s.wire((xm,yo),dm(1)); s.wire(dm(2),rt(dm(2),2.54),dn(rt(dm(2),2.54),2.54)); s.power("-15V",dn(rt(dm(2),2.54),2.54),180)
s.wire(r192(2),(xc,yo)); s.wire((xc,yo),(xm,yo))
xc=xm
jo=s.place("Connector_Audio","AudioJack2_SwitchT","J182","CV OUT 1 V/oct",r192(2)[0]+40.64,no[1],180,fp="Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles",props=P("SX-CONN-014",Manufacturer="Qingpu",MPN="PJ398SM",Supplier="Thonk",Note="3.5 mm Thonkiconn on the top panel beside CV IN (decision 165; panel row: /system); 1 mm M6 washer (SX-MECH-004)"))
s.wire((xc,yo),(jo("T")[0],yo))
s.wire(jo("S"),lt(jo("S"),5.08),dn(lt(jo("S"),5.08),2.54)); gnd(dn(lt(jo("S"),5.08),2.54))
NOCONNECT.append(jo("TN"))
# resonance pot with series resistor and bias diodes
r184=R("R184","12k","SX-R-008",134.62,Y-12.7,0,Note="R184 12k keeps RV183 within Alpha's 0.02 W non-B rating (17 mW, was 21 mW at 10k); provisional with R120/R170: set from the SSI2144 breadboard (simulation/filter/BREADBOARD.md)"); s.wire(r184(1),up(r184(1),2.54)); s.power("+15V",up(r184(1),2.54))
rp=s.place("Device","R_Potentiometer_MountingPin","RV183","10k rev. audio RESONANCE",134.62,Y,180,fp=POTMP,
           props=P("SX-POT-012",Manufacturer="Alpha",MPN="RD901F-40-15K-C10K",Supplier="Tayda",SupplierPN="A-5369",Note="Reverse-audio (C) taper per SSI2144 datasheet Figure 3"))
s.wire(rp("MP"),rt(rp("MP"),10.16)); s.label("RV183_FRAME",rt(rp("MP"),10.16),0)
s.wire(r184(2),rp(3))
s.wire(rp(2),lt(rp(2),5.08)); s.label("QW",lt(rp(2),5.08),180)
s.tp("TP182","QW",lt(rp(2),2.54),"up")
s.tp("TP181","FCV",(104.14+DX,fcv[1]),"up")
gnd((25.4,365.76)); s.tp("TP183","AGND",(25.4,365.76),"up")
yd=Y+8.89
d1=s.place("Device","D","D181","1N4148W",144.78,yd,180,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003"))
d2=s.place("Device","D","D182","1N4148W",157.48,yd,180,fp="Diode_SMD:D_SOD-123",props=P("SX-D-003"))
s.wire(rp(1),(rp(1)[0],yd),d1(2)); s.wire(d1(1),d2(2)); s.wire(d2(1),rt(d2(1),2.54),dn(rt(d2(1),2.54),2.54)); s.power("-15V",dn(rt(d2(1),2.54),2.54))
# resonance limit jumper and L/R link (decision 200)
jl=s.place("Connector_Generic","Conn_01x02","JP182","RES LIMIT: fitted = full",160.02,Y-20.32,0,fp="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
           props=P("SX-CONN-030",Note="Underside (decision 112). Fitted (default): resonance reaches self-oscillation; open: limited to about k = 3 (decision 200)"))
s.wire(jl(1),lt(jl(1),5.08)); s.label("QW",lt(jl(1),5.08),180,"hierarchical","output"); s.wire(jl(2),lt(jl(2),5.08)); s.label("QLIM",lt(jl(2),5.08),180,"hierarchical","output")   # both also to the HPF sheet's damping control (decision 220)
r94=R("R194","10k","SX-R-002",185.42,Y-20.32,Note="L/R resonance link, locks the two oscillations (about 5 %); provisional (decision 200)")
s.wire(r94(1),lt(r94(1),5.08)); s.label("L_QSUM",lt(r94(1),5.08),180); s.wire(r94(2),rt(r94(2),5.08)); s.label("R_QSUM",rt(r94(2),5.08),0)
# bypass button
b=s.place("Switch","SW_Push_DPDT","SW181","FILTER BYPASS (latching)",185.42,Y,0,fp="syntsamix:SW_Latching_8.5x8.5mm_CW_GPBS850L",props=P("SX-SW-001",Manufacturer="CW Industries",MPN="GPBS850L",Supplier="Electrokit",SupplierPN="41012905"))
s.wire(b(2),lt(b(2),5.08)); s.power("VDD",lt(b(2),5.08))   # +5V_SW: 50 uA into its 100k (decision 259)
s.wire(b(5),lt(b(5),5.08)); pgnd(lt(b(5),5.08))
nd=(b(3)[0]+10.16,b(3)[1]); s.wire(b(3),nd)
# series resistor R195 into the DG413 logic inputs (decision 210); on the board it sits at U108
r195=R("R195","10k","SX-R-002",nd[0]+10.16,nd[1]); s.wire(nd,r195(1)); s.wire(r195(2),rt(r195(2),3.81)); s.label("BYP_A",rt(r195(2),3.81),0)
# pot frame jumpers (decision 210): bridged for FR4 panels, cut for a metal panel
for i,(rv,jp) in enumerate((("RV181","JP183"),("RV183","JP184"),("RV184","JP185"))):
    jy=Y-20.32+i*10.16; j_=s.place("Jumper","SolderJumper_2_Bridged",jp,"FRAME",256.54,jy,0,fp="Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm",props=P("none (PCB solder jumper)",Note=f"{rv} frame legs to AGND (decision 210)"))
    s.wire(j_(1),lt(j_(1),12.7)); s.label(f"{rv}_FRAME",lt(j_(1),12.7),180); s.wire(j_(2),rt(j_(2),2.54),dn(rt(j_(2),2.54),2.54)); gnd(dn(rt(j_(2),2.54),2.54))
r186=R("R186","100k","SX-R-007",nd[0],nd[1]-7.62,0); s.wire(nd,r186(2))
g=lt(up(r186(1),2.54),5.08); s.wire(r186(1),up(r186(1),2.54),g); pgnd(g)   # PGND (decision 98); symbol points down beside the resistor
ld=s.place("Device","LED","D183","BYPASS LED",b(6)[0]+22.86,b(6)[1],0,fp="LED_SMD:LED_0805_2012Metric",props=P("SX-D-017",Manufacturer="Hubei KENTO",MPN="KT-0805W",Supplier="LCSC",SupplierPN="C34499"))
s.wire(b(6),ld(1))
r185=R("R185","12k","SX-R-008",ld(2)[0]+8.89,b(6)[1],270); s.wire(ld(2),r185(2)); s.wire(r185(1),rt(r185(1),3.81)); s.power("+15V",rt(r185(1),3.81),270)
NOCONNECT+= [b(1),b(4)]
# supplies: op-amp, OTA and switch power units, unused LM13700 buffers
x=165.1; Y2=345.44
for t in ("U91043","U91053","U91063","U91073"):
    u=OA("TL072",t,3,x,Y2,"SX-IC-007") if t=="U91073" else OA("NE5532",t,3,x,Y2,"SX-IC-004"); s.wire(u(8),up(u(8),5.08)); s.power("+15V",up(u(8),5.08)); s.wire(u(4),dn(u(4),5.08)); s.power("-15V",dn(u(4),5.08)); x+=17.78
u=OA("LM13700","U91035",5,x,Y2,"SX-IC-006",SO16); s.wire(u(11),up(u(11),5.08)); s.power("+15V",up(u(11),5.08)); s.wire(u(6),dn(u(6),5.08)); s.power("-15V",dn(u(6),5.08)); x+=20.32
for t,unit,pin_in,pin_out in (("U91034",4,7,8),("U91032",2,10,9)):
    u=OA("LM13700",t,unit,x,Y2,"SX-IC-006",SO16); s.wire(u(pin_in),lt(u(pin_in),2.54),dn(lt(u(pin_in),2.54),2.54)); gnd(dn(lt(u(pin_in),2.54),2.54)); NOCONNECT.append(u(pin_out)); x+=20.32
u=s.place("Analog_Switch","DG413xY","U91085","DG413DY",x+5.08,Y2,0,5,SO16,P("SX-IC-005",**VI))
s.wire(u(13),up(u(13),5.08)); s.power("+15V",up(u(13),5.08))
s.wire(u(12),up(u(12),2.54),rt(up(u(12),2.54),5.08)); s.power("VDD",rt(up(u(12),2.54),5.08))   # +5V_SW (decision 259)
s.wire(u(5),dn(u(5),5.08)); gnd(dn(u(5),5.08))
s.wire(u(4),dn(u(4),2.54),rt(dn(u(4),2.54),5.08)); s.power("-15V",rt(dn(u(4),2.54),5.08))
k=191; x=330.2
for i in range(8):
    cpos=C(f"C{k}","100n","SX-C-002",x,Y2-7.62,0); s.power("+15V",cpos(1)); gnd(cpos(2)); k+=1
    cneg=C(f"C{k}","100n","SX-C-002",x,Y2+20.32,0); s.wire(cneg(1),up(cneg(1),2.54)); s.power("-15V",up(cneg(1),2.54),180); gnd(cneg(2)); k+=1
    x+=12.7
c5=C("C207","100n","SX-C-002",x,Y2-7.62,0); s.power("VDD",c5(1)); gnd(c5(2))   # U108's logic supply pin 12 (decisions 257, 259)

HERE=os.path.dirname(os.path.abspath(__file__)); CARD=os.path.dirname(HERE)+'/'
T=os.path.join(HERE,'build')+'/'; os.makedirs(T,exist_ok=True)
json.dump([["kicad_set_project",{"project_dir":CARD.rstrip('/'),"sch_file":CARD+'filter.kicad_sch'}],["sch_build_circuit",s.build_args()]],open(T+'calls_filter_wired.json','w'))
json.dump({"no_connect":NOCONNECT},open(T+'filter_wired_extra.json','w'))
print(len(s.symbols),"symbols",len(s.wires),"wires",len(s.labels),"labels",len(s.powers),"power symbols")
