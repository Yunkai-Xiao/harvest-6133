"""Measure the evaluated neck including both buried ends and estimate the free span."""
import bpy as b, sys, csv, json
from pathlib import Path
from mathutils import Vector as V
from math import sqrt

def free_length(rings,parts):
    # Intersect each segment with the analytic ellipsoids behind the four shells.
    inv=[o.matrix_world.inverted() for o in parts]
    total=0
    for x,y in zip(rings,rings[1:]):
        blocked=[]
        for m in inv:
            p=m@x
            d=m@y-p
            a=d.dot(d)
            b=p.dot(d)
            det=b*b-a*(p.dot(p)-1)
            if det>0:
                u=max(0,(-b-sqrt(det))/a)
                v=min(1,(-b+sqrt(det))/a)
                if v>u:blocked.append((u,v))
        cur=0
        for u,v in sorted(blocked):
            total+=max(0,u-cur)*(x-y).length
            cur=max(cur,v)
        total+=(1-cur)*(x-y).length
    return total

s=b.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(exist_ok=True,parents=True)
birds=['Flour','Ash']
shells={n:[o for o in b.data.collections['CH_'+n].objects if o.name.split('.')[0] in
           (n+'Breast','Apron','Dome','Chin')] for n in birds}
assert all(len(shells[n])==4 for n in birds)
rows=[]
for f in range(1,433):
    s.frame_set(f)
    deps=b.context.evaluated_depsgraph_get()
    row=[f]
    for name in birds:
        o=s.objects[name+'.Neck'].evaluated_get(deps)
        mesh=o.to_mesh()
        vs=[o.matrix_world@v.co for v in mesh.vertices]
        o.to_mesh_clear()
        # Blender 4.5.18 stores both isolated end caps first, then 30 rings.
        assert len(vs)==448
        rings=[sum(vs[k:k+14],V())/14 for k in range(28,len(vs),14)]
        p0=s.objects[name+'.N0'].matrix_world.translation
        p1=s.objects[name+'.N5'].matrix_world.translation
        assert (p0-rings[0]).length<.001 and (p1-rings[-1]).length<.001
        # A change in end-to-end distance at constant arc length shows bending.
        chords=[v-u for u,v in zip(rings,rings[1:])]
        bend=sum(a.angle(c) for a,c in zip(chords,chords[1:]))*180/3.141592653589793
        ratios=[]
        for j,(a,c) in enumerate(zip(chords,chords[1:]),1):
            radius=(vs[28+14*j]-rings[j]).length
            ratios.append(radius*a.angle(c)*2/(a.length+c.length))
        row.extend([sum((v-u).length for u,v in zip(rings,rings[1:])),free_length(rings,shells[name]),(p1-p0).length,bend,max(ratios)])
    rows.append(row)
labels=['frame']+[n+suffix for n in birds for suffix in ('_m','_free_m','_chord_m','_turn_deg','_radius_ratio')]
with (out/'neck.csv').open('w',newline='') as fp:
    w=csv.writer(fp);w.writerow(labels);w.writerows(rows)
report={}
for i,n in enumerate(labels[1:],1):
    a=[r[i] for r in rows]
    report[n]=dict(min=min(a),max=max(a),max_step=max(abs(y-x) for x,y in zip(a,a[1:])),min_frame=a.index(min(a))+1,max_frame=a.index(max(a))+1)
print(report)
(out/'neck.json').write_text(json.dumps(report,indent=2),'utf8')
if '--baseline' not in sys.argv:
    for n in birds:
        a=report[n+'_m']
        assert 0.957 < a['min'] <= a['max'] < 0.958 and a['max']-a['min']<.00001


        assert report[n+'_chord_m']['max']-report[n+'_chord_m']['min']>.06
        assert report[n+'_radius_ratio']['max']<1
