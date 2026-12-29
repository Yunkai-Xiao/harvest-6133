"""Temporary inspection cameras. Render without storing changes to the master."""
import bpy as b,sys
from pathlib import Path
from mathutils import Vector as V
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(parents=True,exist_ok=True)
prefs=b.context.preferences.addons['cycles'].preferences
try:
 prefs.compute_device_type='OPTIX'
 prefs.refresh_devices()
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
except (TypeError,RuntimeError):pass
s=b.context.scene
s.cycles.samples=36
s.timeline_markers.clear()
s.render.image_settings.color_depth='8'
s.render.resolution_x=960;s.render.resolution_y=540
for f,target,offset in [(201,'FlourWrist1',(-.32,1.9,.31)),(260,'AshBreast',(-.44,2.9,-.145)),(349,'Long wheat roll',(1,2.15,.49))]:
 s.frame_set(f)
 d=b.data.cameras.new('Inspection');o=b.data.objects.new('Witness',d)
 s.collection.objects.link(o);s.camera=o
 aim=s.objects[target].matrix_world.translation.copy()
 if f==260:aim.x-=.805
 if f==349:aim.z+=.12
 o.location=aim+V(offset);o.rotation_euler=(-V(offset)).to_track_quat('-Z','Y').to_euler()
 d.lens=49
 s.render.filepath=str(out/f'cue-{f}.png')
 b.ops.render.render(write_still=True)

