"""Blender 4.5.18. Checks are in memory only. Pass an output directory after --."""
import bpy as b, json, sys, csv
from pathlib import Path
from mathutils import Vector as V
root=Path(b.data.filepath).resolve().parents[1]
out=Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(parents=True,exist_ok=True)
s=b.context.scene
arms=[a for a in s.objects if a.type=='ARMATURE']
shots=list(csv.DictReader((root/'shotlist.csv').open(encoding='utf8')))
assert not b.data.libraries and not b.utils.blend_paths(absolute=True,packed=False)
assert len(arms)==2
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1
assert len(s.timeline_markers)==len(shots)==7
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100)
assert s.render.fps==24 and s.render.fps_base==1
assert (s.frame_start,s.frame_end)==(1,432)
assert s.render.image_settings.color_depth=='16'
report={'blender':b.app.version_string,'external_files':0,'objects':len(s.objects),'materials':len(b.data.materials),'meshes':len(b.data.meshes),'armatures':{o.name:len(o.data.bones) for o in arms},'cameras':[]}
for shot in shots:
    a,z=int(shot['first_frame']),int(shot['last_frame'])
    s.frame_set(a)
    cam=s.camera
    old=cam.matrix_world.translation.copy()
    assert cam.name==shot['camera'] and s.timeline_markers[cam.name].frame==a
    s.frame_set(z)
    distance=(old-cam.matrix_world.translation).length
    assert s.camera==cam and distance>.01
    report['cameras'].append([cam.name,a,z,distance])
s.frame_set(202)
deps=b.context.evaluated_depsgraph_get()
def loc(o):return o.evaluated_get(deps).matrix_world.translation.copy()
def verify(name,bone,part):
    ctrl=s.objects[name].pose.bones[bone]
    shape=s.objects[part]
    start=loc(shape)
    ctrl.location.x+=.025
    b.context.view_layer.update()
    delta=(loc(shape)-start).length
    assert abs(delta-.025)<.0001,(part,delta)
    ctrl.location.x-=.025
    b.context.view_layer.update()
    return delta
report['changes_m']=[verify('Flour','Cuff1','FlourWrist1'),verify('Ash','Jaw','Beak.003'),verify('Flour','Foot1','Flour.Foot1')]
def neck():
    curve=s.objects['Ash.Neck'].evaluated_get(deps)
    me=curve.to_mesh()
    pts=[v.co.copy() for v in me.vertices]
    curve.to_mesh_clear()
    return pts
pts=neck()
ctrl=s.objects['Ash'].pose.bones['N3']
ctrl.location.z+=.1
b.context.view_layer.update()
report['neck_deform_m']=max((x-y).length for x,y in zip(pts,neck()))
assert report['neck_deform_m']>.035
print(report)
(out/'edit.json').write_text(json.dumps(report,indent=2),'utf8')
with (out/'motion.csv').open('w',newline='')as fp:
    w=csv.writer(fp)
    labels=['Flour.Head','Ash.Head','Long wheat roll','Flour.Torso','Ash.Torso','Flour.Wrist1']
    labels[-1]='FlourWrist1'
    w.writerow(['frame','shot']+[n+'_'+a for n in labels for a in 'xyz'])
    for frame in range(1,433):
        s.frame_set(frame)
        w.writerow([frame,s.camera.name]+[round(v,6) for n in labels for v in loc(s.objects[n])])


