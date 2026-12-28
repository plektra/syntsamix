# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""After a redraw: A4 paper, project name on the symbol instances, and the new root uuid in the project file."""
import json,os,re
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/master-xlr'
s=open(P+'.kicad_sch').read().replace('(paper "A2")','(paper "A4")').replace('(project ""','(project "master-xlr"')
open(P+'.kicad_sch','w').write(s)
u=re.search(r'\(uuid "([^"]+)"\)',s).group(1); p=json.load(open(P+'.kicad_pro'))
p['sheets']=[[u,'Root']]; p['schematic']['top_level_sheets']=[{"filename":"master-xlr.kicad_sch","name":"master-xlr","uuid":u}]
open(P+'.kicad_pro','w').write(json.dumps(p,indent=2)+'\n')
