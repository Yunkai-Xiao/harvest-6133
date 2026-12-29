import bpy as b
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
s=b.context.scene;deps=b.context.evaluated_depsgraph_get()
def group(name,labels):
 return [o for o in b.data.collections[name].objects if o.name.split('.')[0] in labels.split()]
def verts(o):
 ob=o.evaluated_get(deps);me=ob.to_mesh();vs=[ob.matrix_world@v.co for v in me.vertices];ob.to_mesh_clear();return vs
def tree(o):
 return BVHTree.FromPolygons(verts(o),[p.vertices[:] for p in o.evaluated_get(deps).data.polygons])
def gap(T,o):
 return min(T.find_nearest(p)[3] for p in verts(o))*1000

import json,csv,sys
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
G=[group('CH_'+n,'Beak') for n in ('Flour','Ash')]
aprons=[group('CH_'+n,'Apron')[0] for n in ('Flour','Ash')]
feet=[[x for x in group('CH_'+n,'Toe') if x.parent.name.endswith(str(j)) and x.parent.name==n+'.Foot'+str(j)] for n in ['Flour','Ash'] for j in [-1,1]]
print([len(g) for g in feet],flush=True)
hits={};rows=[];maxdiff=0;minz=100;wing=[];chest=[];footz=[];slip=[];last={}
def hit(key):
 hits.setdefault(key,[]).append(f)
def distance(t,x):
 v=verts(x)
 edges=t.overlap(tree(x))
 if edges:hit('overlap '+x.name)
 return min(t.find_nearest(p)[3] for p in v)*1000
for f in range(1,433):
 s.frame_set(f)
 row=[f]
 T=tree(s.objects['Crust'])
 for j,pair in enumerate(G):
  locked=(78 if j else 64)<=f<=(283 if j else 290) or j and f>=342
  for beak in pair:
   if not locked:
    if T.overlap(tree(beak)):hit('transit '+beak.name)
    row.append('')
   else:
    d=distance(T,beak)
    maxdiff=max(maxdiff,d);row.append(d)
    if d>2:hit('gap '+beak.name)
   if 56<=f<=84 or 327<=f<=350:
    z=min(v.z for v in verts(beak))
    minz=min(minz,z)
    if z<-.001:hit('ground '+beak.name)
 ww=cc=''
 if 178<=f<=231:
  ww=distance(tree(s.objects['AshBreast']),s.objects['FlourWrist1'])
  if 195<=f<=211:wing.append(ww)
 if 175<=f<=290:
  cc=distance(tree(aprons[0]),aprons[1])
  if 245<=f<=278:chest.append(cc)
 if 150<=f<=301:
  for o in b.data.collections['CH_Flour'].objects:
   if not o.name.startswith(('Flight feather','Coverts','Scallop','Wrist plumage')):continue
   if o.parent.name not in ('Flour.Wing1','Flour.Cuff1'):continue
   if tree(s.objects['AshBreast']).overlap(tree(o)):hit('wing intrudes '+o.name)
 ground=[]
 for k,g in enumerate(feet):
  z=min(v.z for v in verts(g[1]));ground.append(z*1000)
  pt=g[1].matrix_world.translation.copy()
  if k in last and last[k][1]<.0001 and z<.0001:
   slip.append((pt-last[k][0]).length*1000)
   if slip[-1]>1:hit('slip'+str(k))
  last[k]=(pt,z)
 for j in (0,2):
  h=min(ground[j:j+2]);footz.append(h)
  if abs(h)>1:hit('foot'+str(j))
 rows.append(row+[ww,cc]+ground)
report={'frames':len(rows),'max_bite_sample_mm':maxdiff,'lowest_bill_m':minz,'wrist_range_mm':[min(wing),max(wing)],'apron_mm':[min(chest),max(chest)],'foot_mm':[min(footz),max(footz)],'max_planted_step_mm':max(slip),'flags':hits}
print(str(report)[:1200])
(out/'contact.json').write_text(json.dumps(report,indent=1),'utf8')
with (out/'contact.csv').open('w',newline='')as fp:
 w=csv.writer(fp);w.writerow('frame flourUpper_mm flourLower_mm ashUpper_mm ashLower_mm wrist_mm chest_mm whiteR_mm whiteL_mm ashR_mm ashL_mm'.split());w.writerows(rows)
assert not hits and len(rows)==432 and maxdiff<2 and max(slip)<1 and max(chest)<1 and max(wing)<1

