# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Build the master XLR board PCB from the schematic netlist (run with KiCad's own Python, KiCad closed).

The front (F) is the component side: it faces the rear piece, and is drawn as seen from behind the mixer, so
MAIN L is at the left. The leads come in from the back (B). Origin (0, 0) = axis of the left XLR, y down.
Outline 54 x 31 mm: limits from the cheeks model (axis pitch 28 mm, the booth row board about 18 mm above the
axis, the bottom rear rail about 23 mm below it, the next jack column to the side).
"""
import os,subprocess,xml.etree.ElementTree as ET
import pcbnew
from pcbnew import F_Cu,B_Cu,F_SilkS,B_SilkS,Edge_Cuts,VECTOR2I,FromMM
HERE=os.path.dirname(os.path.abspath(__file__)); CARD=os.path.dirname(HERE)+'/'; STEM=CARD+'master-xlr'
CLI=os.environ.get('KICAD_CLI','/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli')
STD='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
OX,OY=120.0,90.0; PITCH=28.0
LEFT,RIGHT,TOP,BOTTOM=-13.0,PITCH+13.0,-16.0,15.0
at=lambda x,y: VECTOR2I(FromMM(OX+x),FromMM(OY+y))
if os.path.exists(CARD+'~master-xlr.kicad_pcb.lck'): raise SystemExit('close the board in KiCad first')
os.makedirs(HERE+'/build',exist_ok=True)
subprocess.run([CLI,'sch','export','netlist','--format','kicadxml','-o',HERE+'/build/pcb.xml',STEM+'.kicad_sch'],check=True,capture_output=True)
x=ET.parse(HERE+'/build/pcb.xml')
if os.path.exists(STEM+'.kicad_pcb'): os.remove(STEM+'.kicad_pcb')
b=pcbnew.NewBoard(STEM+'.kicad_pcb'); b.SetCopperLayerCount(2)
nets={}; pin={}
for n in x.iter('net'):
    ni=pcbnew.NETINFO_ITEM(b,n.get('name')); b.Add(ni); nets[n.get('name')]=ni
    for nd in n.iter('node'): pin[(nd.get('ref'),nd.get('pin'))]=ni
def load(fpid):
    lib,name=fpid.split(':'); d=(CARD+'../libs/' if lib=='syntsamix' else STD)+lib+'.pretty'
    fp=pcbnew.FootprintLoad(d,name); fp.SetFPID(pcbnew.LIB_ID(lib,name)); return fp
pads={}
for c in x.iter('comp'):
    ref=c.get('ref'); fp=load(c.findtext('footprint')); b.Add(fp)
    fp.SetReference(ref); fp.SetValue(c.findtext('value'))
    fp.SetPath(pcbnew.KIID_PATH(c.find('sheetpath').get('tstamps')+c.findtext('tstamps').split()[0]))
    for f in c.iter('field'):
        if f.get('name') not in ('Footprint','Reference','Value'):
            fp.SetField(f.get('name'),f.text or '')
    fp.SetExcludedFromBOM(any(p.get('name')=='exclude_from_bom' for p in c.iter('property')))
    ox=0 if ref in ('J1','J3') else PITCH
    if ref in ('J1','J2'): fp.SetPosition(at(ox-3.81,0))
    else:   # wire pads on the back, pad 1 at the left as seen from the front
        fp.SetPosition(at(ox-4.6,-7)); fp.Flip(fp.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        if fp.FindPadByNumber('3').GetPosition().x<fp.FindPadByNumber('1').GetPosition().x: fp.SetOrientationDegrees(fp.GetOrientationDegrees()+180)
    for f in fp.GetFields(): f.SetVisible(False)
    for p in fp.Pads():
        if p.GetNumber(): p.SetNet(pin[(ref,p.GetNumber())]); pads[(ref,p.GetNumber())]=p.GetPosition()
# the drawing's hole pattern against the placed pads (Neutrik ST-NC3MAV index C, component side)
for ref,ox in (('J1',0),('J2',PITCH)):
    for n,(px,py) in {'1':(-3.81,0),'2':(3.81,0),'3':(0,3.81),'G':(0,8.25)}.items():
        assert (pads[(ref,n)]-at(ox+px,py)).EuclideanNorm()<FromMM(0.005),(ref,n)
def track(net,w,*pts,layer=F_Cu):
    for p,q in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(p); t.SetEnd(q); t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
for j,w,ox in (('J1','J3',0),('J2','J4',PITCH)):
    P=lambda px,py: at(ox+px,py)
    track(pin[(j,'2')],1.0,pads[(w,'2')],pads[(j,'2')])
    track(pin[(j,'3')],1.0,pads[(w,'3')],P(7.4,-4.2),P(7.4,1.01),P(4.6,3.81),pads[(j,'3')])
    for layer in (F_Cu,B_Cu): track(pin[(j,'1')],1.5,pads[(w,'1')],pads[(j,'1')],P(-3.81,4.44),pads[(j,'G')],layer=layer)   # lead ground, pin 1 and G
    tie=load('syntsamix:CableTie_2x3.2mm_P10mm'); b.Add(tie); tie.SetPosition(P(0,-12)); tie.SetReference('TIE'+('1' if ox==0 else '2'))
    tie.Reference().SetVisible(False); tie.Value().SetVisible(False)
r=pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetStart(at(LEFT,TOP)); r.SetEnd(at(RIGHT,BOTTOM)); r.SetLayer(Edge_Cuts); r.SetWidth(FromMM(0.1)); b.Add(r)
for layer in (F_Cu,B_Cu):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(pin[('J1','1')]); z.SetZoneName('AGND '+('F' if layer==F_Cu else 'B')); z.SetLocalClearance(FromMM(0.5)); z.SetMinThickness(FromMM(0.3))
    z.SetThermalReliefGap(FromMM(0.4)); z.SetThermalReliefSpokeWidth(FromMM(1.0)); o=z.Outline(); o.NewOutline()
    for px,py in ((LEFT+.5,TOP+.5),(RIGHT-.5,TOP+.5),(RIGHT-.5,BOTTOM-.5),(LEFT+.5,BOTTOM-.5)): o.Append(at(px,py))
    b.Add(z)
def text(s,px,py,layer=B_SilkS,h=1.0):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(at(px,py)); t.SetLayer(layer); t.SetTextSize(VECTOR2I(FromMM(h),FromMM(h))); t.SetTextThickness(FromMM(0.15 if h<1.2 else 0.2)); t.SetMirrored(layer==B_SilkS); b.Add(t)
for side,ox,card in (('L',0,'J701'),('R',PITCH,'J702')):
    text(f'MAIN {side}',ox,-14.6,h=1.3); text(f'TO {card}',ox,-10.2,h=0.9)
    for n,px in (('GND',-7.6),('HOT',0),('COLD',7.9)): text(n,ox+px,-7 if n!='HOT' else -4.9)
text('SYNTSAMIX MASTER XLR',PITCH/2,13.2); text('REV 0.1',PITCH/2,11.4)
text('THIS SIDE TO REAR PANEL',PITCH/2,-14.4,F_SilkS,0.9)
tb=b.GetTitleBlock(); tb.SetTitle('Master XLR board'); tb.SetDate('2026-12-28'); tb.SetRevision('0.1'); tb.SetCompany('Syntsamix')
pcbnew.SaveBoard(STEM+'.kicad_pcb',b)
b=pcbnew.LoadBoard(STEM+'.kicad_pcb')   # reload so the pour uses the project's clearance rules
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(STEM+'.kicad_pcb',b)
print('board',RIGHT-LEFT,'x',BOTTOM-TOP,'mm')
