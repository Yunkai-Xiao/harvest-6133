import bpy as b, math, random, sys
from math import sin,cos,pi,atan2,sqrt,radians
from mathutils import Vector as V, Quaternion as Q, Euler
from pathlib import Path
base=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.world=b.data.worlds.new('Honey air');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.45,.65,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.36
s.render.engine='BLENDER_EEVEE_NEXT'
s.eevee.taa_render_samples=32;s.eevee.use_gtao=True;s.eevee.gtao_distance=.36
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.fps=24
s.frame_start=1;s.frame_end=432;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
s.render.image_settings.compression=25
s.render.filepath='//../04_render/Take_';s.render.use_stamp=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
b.context.preferences.filepaths.save_version=0
rng=random.Random(6133); U=rng.uniform; C=rng.choice
def col(n):
 global group
 group=b.data.collections.new(n);s.collection.children.link(group)
def obj(n,d=None,p=None,l=(0,0,0)):
 o=b.data.objects.new(n,d);group.objects.link(o);o.parent=p;o.location=l
 if not d:o.empty_display_size=.04
 return o
def rgb(h):
 return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(n,h,rough=.62,metal=0,glow=0,fiber=0):
 m=b.data.materials.new(n);m.diffuse_color=rgb(h);m.use_nodes=True
 t=m.node_tree;bs=t.nodes.get('Principled BSDF');a=bs.inputs
 a['Base Color'].default_value=rgb(h);a['Roughness'].default_value=rough;a['Metallic'].default_value=metal
 if glow:a['Emission Color'].default_value=rgb(h);a['Emission Strength'].default_value=glow
 if fiber:
  a['Sheen Weight'].default_value=.22 if fiber>32 else .04
  noise=t.nodes.new('ShaderNodeTexNoise');noise.location=(-620,-90)
  noise.inputs['Scale'].default_value=fiber;noise.inputs['Detail'].default_value=2.3
  bump=t.nodes.new('ShaderNodeBump');bump.location=(-280,-180);bump.inputs['Strength'].default_value=.15;bump.inputs['Distance'].default_value=.012 if fiber>32 else .052
  t.links.new(noise.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],a['Normal'])
  mix=t.nodes.new('ShaderNodeMixRGB');mix.location=(-300,170);mix.inputs[1].default_value=tuple(v*.48 for v in rgb(h));mix.inputs[2].default_value=tuple(v*1.26 for v in rgb(h))
  t.links.new(noise.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],a['Base Color'])
 return m
def mesh(n,verts,faces,m,smooth=True):
 d=b.data.meshes.new(n);d.from_pydata(verts,[],faces);d.materials.append(m)
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(faces))
 d.update();return d
cache={}
def sphere(m,N=24):
 k=(m.name,N)
 if k not in cache:
  vs=[(0,0,-1)];fs=[]
  for j in range(1,N//2):
   a=pi*j/(N//2)-pi/2
   for i in range(N):
    u=i*2*pi/N;vs.append((cos(a)*cos(u),cos(a)*sin(u),sin(a)))
  vs.append((0,0,1));e=len(vs)-1
  for i in range(N):
   a=1+i;v=1+(i+1)%N
   fs.extend([(0,v,a),(e,e-N+i,e-N+(i+1)%N)])
   for j in range(N//2-2):
    t=j*N;fs.append((a+t,v+t,v+t+N,a+t+N))
  cache[k]=mesh(m.name,vs,fs,m)
 return cache[k]
def ball(p,n,l,r,m,rot=None,N=24):
 o=obj(n,sphere(m,N),p,l);o.scale=r if type(r)!=float and type(r)!=int else (r,r,r)
 if rot:o.rotation_euler=rot
 return o
def tube(p,n,pts,r,m):
 d=b.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2;d.resolution_u=8;d.use_fill_caps=True
 sp=d.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for v,l in zip(sp.bezier_points,pts):
  v.co=l[:3];v.handle_left_type=v.handle_right_type='AUTO'
  if len(l)>3:v.radius=l[3]
 d.materials.append(m);return obj(n,d,p)
def vector(o,v):
 o.rotation_mode='QUATERNION';o.rotation_quaternion=V(v).to_track_quat('Z','Y')
def rod(p,n,x,y,r,m,N=16):
 a=V(x);v=V(y)-a;o=ball(p,n,a+v*.5,(r,r,v.length*.5+r*.55),m,N=N);vector(o,v);return o
def key(o,prop,x,f):
 setattr(o,prop,x);o.keyframe_insert(data_path=prop,frame=f)
def move(o,l,f):key(o,'location',l,f)
def rot(o,r,f):key(o,'rotation_euler',r,f)
def scale(o,r,f):key(o,'scale',r if isinstance(r,(tuple,V)) else (r,)*3,f)
def pose(o,f,l=None,r=None):
 if l is not None:move(o,l,f)
 if r is not None:rot(o,r,f)
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def ramp(f,a,b):return smooth((f-a)/(b-a))
def interp(f,*pts):
 val=pts[0][1]
 for (a,x),(z,y) in zip(pts,pts[1:]):val+=(y-x)*ramp(f,a,z)
 return val
sign=(-1,1)
def rig(name,names):
 data=b.data.armatures.new(name);ob=obj(name,data);b.context.view_layer.objects.active=ob
 b.ops.object.mode_set(mode='EDIT');eb=data.edit_bones
 for n in names:
  v=eb.new(n);v.head=(0,0,0);v.tail=(0,.11,0)
  if names[n]:v.parent=eb[names[n]]
 b.ops.object.mode_set(mode='OBJECT');data.display_type='STICK'
 bones=ob.pose.bones;anchors={}
 for n in names:
  bones[n].rotation_mode='XYZ';o=obj(name+'.'+n,None,ob);o.parent_type='BONE';o.parent_bone=n;o.location.y=-.11;anchors[n]=o
 return ob,bones,anchors
from mathutils import Matrix
cream=mat('Porcelain down','FFFAE5',fiber=72);ivory=mat('Pearl','F1E3C9',fiber=72);white=mat('Buttermilk','FFFDF4',fiber=70)
grey=mat('Slate down','73849B',fiber=68);mist=mat('Dove','AABAC4',fiber=66);blue=mat('Steel','44536E',fiber=72)
ink=mat('Lashes','302031');pupil=mat('Obsidian','1D1420',.18);glint=mat('Eye glint','FFF8DB',.16,0,1.7)
iris=mat('Amber rim','A95125');sunset=mat('Bill','FF841B',.37);peel=mat('Mandarin','EB5215');clay=mat('Feet','F8791A',.49)
rose=mat('Rose cheeks','FA8970');warm=mat('Saffron','FFC335')
crust=mat('Baked roll','C76014',fiber=38);crack=mat('Golden scores','FFCD66',fiber=55);grain=mat('Sesame','FFF0B5')
def shell(p,name,rows,m,N=32):
 # x, lateral radius, height, elevation
 vs=[];fs=[]
 for j,(x,y,z,h) in enumerate(rows):
  for i in range(N):
   t=i*2*pi/N;vs.append((x,y*cos(t),h+z*sin(t)))
   c=j*N+i;d=j*N+(i+1)%N
   if j:fs.append((c-N,d-N,d,c))
 fs.extend([tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))])
 o=obj(name,mesh(name,vs,fs,m),p)
 md=o.modifiers.new('Soft edge','SUBSURF');md.levels=1;md.render_levels=1
 return o
def bindneck(root,A,m):
 d=b.data.curves.new('NeckSpline','CURVE');d.dimensions='3D';d.resolution_u=6;d.bevel_depth=.139;d.bevel_resolution=5;d.use_fill_caps=True
 sp=d.splines.new('NURBS');sp.points.add(5);sp.order_u=4;sp.use_endpoint_u=True
 d.materials.append(m);o=obj(root.name+'.Neck',d)
 for i,r in enumerate([1.74,1.38,1.075,.957,.99,1.13]):
  p=sp.points[i];p.co=(0,0,0,1);p.radius=r
  h=o.modifiers.new('Bend'+str(i),'HOOK');h.object=A['N'+str(i)];h.vertex_indices_set([i]);h.matrix_inverse=Matrix.Identity(4)
def goose(name,g):
 col('CH_'+name)
 names={'Torso':None,'Head':None,'Jaw':'Head','Top':'Head','Fan':'Torso','Crest':'Head','Blink':'Head'}
 for i in range(6):names['N'+str(i)]=None
 for j in sign:
  for n in ['Wing','Cuff','Foot','Leg']:names[n+str(j)]=None
 root,po,A=rig(name,names)
 body=A['Torso'];head=A['Head']
 coat,light,tip,tuft=(grey,mist,blue,blue)if g else(cream,white,ivory,cream)
 bindneck(root,A,coat)
 ball(body,name+'Breast',(0,0,0),(.80,.49,.566),coat,N=56)
 ball(body,'Apron',(.13,0,-.117),(.675,.475,.49),light,N=48)
 for k in range(5):
  ball(A['Fan'],'Quill',(-.164,(k-2)*.086,.018*abs(k-2)),(.31,.092,.087),tip if k%2 else coat,(0,.38,(2-k)*.15))
 ball(head,'Dome',(0,0,.017),(.357,.318,.339),coat,N=48)
 ball(head,'Chin',(.044,0,-.098),(.322,.306,.242),light,N=44)
 for k in range(3):
  tube(A['Crest'],'Cowlick',[(0,(k-1)*.046,0),(-.045,(k-1)*.06,.112,.93),(-.172-.038*k,(k-1)*.09,.125+.058*(k%2),.04)],.052,tuft)
 for j in sign:
  # expressive eyes, feather brows and blush
  E=A['Blink'];side=str(j)
  ball(head,'Blush',(-.024,j*.308,-.078),(.092,.019,.044),rose if not g else mat('Coral'+side,'ED9673'))
  ball(E,'Eye ring',(.127,j*.283,0),(.086,.040,.104),iris if g else peel)
  ball(E,'Iris',(.131,j*.295,0),(.08,.055,.099),pupil)
  ball(E,'Shine',(.152,j*.345,.036),.024,glint,N=16)
  ball(E,'Shine',(.106,j*.349,-.032),.009,glint,N=12)
  tube(head,'Brow',[(.03,j*.278,.171,.16),(.108,j*.273,.18),(.206,j*.237,.145 if g else .156,.23)],.024,ink if g else iris)
  ball(A['Top'],'Nostril',(.185,j*.113,.077),(.036,.011,.015),ink,(0,.17,0),20)
 for upper in (True,False):
  h=1 if upper else -1
  rows=[(x,r,z*(1 if upper else .66),h*(z*(1 if upper else .66)-.003)) for x,r,z in [(-.064,.09,.070),(.038,.165,.103),(.122,.151,.076),(.229,.126,.045),(.35,.119,.038),(.431,.091,.041),(.46,.042,.027),(.468,.009,.012)]]
  shell(A['Top' if upper else 'Jaw'],'Beak',rows,sunset if upper else peel)
  ball(A['Top' if upper else 'Jaw'],'Lip',(.109,0,h*.002),(.095,.118,.007),iris)
 for j in sign:
  J=str(j);wing=A['Wing'+J];cuff=A['Cuff'+J];foot=A['Foot'+J];leg=A['Leg'+J]
  ball(wing,'Coverts',(.308,0,0),(.44,.137,.313),coat,N=36)
  for k in range(5):
   ball(wing,'Flight feather',(.58-.026*abs(k-2),.022*j,(k-2)*.115),(.365-.026*abs(k-2),.092,.115),tip,(0,.095*(2-k),0))
   ball(wing,'Scallop',(.39-.03*abs(k-2),-.109*j,(k-2)*.105),(.20,.069,.093),light if k%2 else coat,(0,.10*(2-k),0))
  ball(cuff,name+'Wrist'+J,(0,0,0),.148,light,N=32)
  if not g and j==1:
   for k in range(-1,2):
    ball(cuff,'Wrist plumage',(-.139,.006,k*.087),(.144,.128,.091),light,(0,k*.265,0))
  ball(leg,'Tarsus',(0,0,.50),(.058,.055,.57),clay,N=20)
  ball(leg,'Hock',(0,0,.77),(.104,.11,.29),light)
  ball(foot,'Heel',(-.012,0,.088),(.097,.079,.079),clay)
  for k in [-1,0,1]:
   ball(foot,'Toe',(.115,k*.079,.055),(.21 if not k else .179,.061,.055),clay,(0,0,k*.49))
  ball(foot,'Paddle',(.132,0,.049),(.141,.148,.038),clay)
 return root,po,A
birds=[goose('Flour',False),goose('Ash',True)]
col('PR_Bakery')
loaf=obj('Long wheat roll')
shell(loaf,'Crust',[(-.605,.008,.008,0),(-.583,.062,.057,0),(-.53,.10,.094,0),(-.36,.119,.117,0),(0,.122,.12,0),(.36,.119,.117,0),(.53,.10,.094,0),(.583,.062,.057,0),(.605,.008,.008,0)],crust,40)
for j in range(-2,3):
 ball(loaf,'Score',(j*.166,0,.087),(.045,.10,.029),crack,(0,0,-.39))
 for l in range(5):
  t=U(.42,2.72)
  ball(loaf,'Pip',(j*.166+U(-.055,.055),.111*cos(t),.113*sin(t)),(.014,.007,.007),grain,(t,0,U(-1,1)),12)

def track(f,arr):
 if f<=arr[0][0]:return V(arr[0][1:])
 for a,z in zip(arr,arr[1:]):
  if f<=z[0]:return V(a[1:]).lerp(V(z[1:]),ramp(f,a[0],z[0]))
 return V(arr[-1][1:])
def yaw(a):return Q((0,0,1),a)
def tilt(a):return Q((0,1,0),a)
def qpose(p,f,x,q):
 p.rotation_mode='QUATERNION';move(p,x,f);key(p,'rotation_quaternion',q,f)
def stretch(p,f,x,v,r=1):
 qpose(p,f,x,v.to_track_quat('Z','Y'));scale(p,(r,r,v.length),f)
def lerp(a,z,t):return a+(z-a)*t
def blocking(f):
 # roll centre, pitch and in-plane angle
 x,y,z,t,a=track(f,[
 (1,-1.89,-1.395,.45,0,-.56),(13,-.67,-.52,.124,0,-.32),(19,-.32,-.43,.21,0,-.18),(32,.0,0,.12,0,0),(60,0,0,.12,0,0),(64,0,0,.161,.08,0),(73,-.07,0,.211,.155,0),(78,-.03,0,.21,.018,0),
 (90,0,0,.78,-.12,0),(103,0,0,1.58,0,0),(112,-.23,0,1.67,.09,0),(124,.22,0,1.35,-.20,0),(132,.15,0,1.48,-.10,0),(144,-.32,0,1.62,.21,0),(152,-.28,0,1.46,.13,0),(162,.18,0,1.69,-.16,0),(172,.02,0,1.87,-.07,0),
 (185,-.09,0,2.23,.18,0),(196,.03,.01,2.46,.13,0),(204,.17,.01,2.42,.07,0),(215,.27,0,2.35,.14,0),(226,.22,0,2.16,.13,0),(240,.06,0,2.24,-.09,0),(251,-.18,0,2.36,-.18,0),(261,.04,0,2.32,.08,0),(271,-.106,0,2.45,-.13,0),(280,0,0,2.29,.06,0),(284,-.09,0,2.32,-.10,0),
 (290,-.56,0,2.54,-.36,0),(296,-.30,-.03,2.71,-.68,.04),(304,.075,0,1.94,-.72,.06),(312,.41,0,.29,-.31,.03),(318,.56,0,.47,.29,0),(325,.72,0,.12,0,0),(329,.77,0,.18,-.06,0),(334,.81,0,.12,0,0),(339,.81,0,.12,0,0),(342,.81,0,.233,0,0)])
 if 296<f<312:
  u=(f-296)/16
  x=lerp(-.30,.41,u);z=2.71-2.42*u*u
 if 312<f<325:
  u=(f-312)/13
  z=lerp(.29,.12,u)+1.05*u*(1-u)
 if 325<f<334:
  u=(f-325)/9;z=.12+.24*u*(1-u)
 return V((x,y,z)),yaw(a)@tilt(t)
def baseTorso(g,f):
 if not g:
  x,y,z=track(f,[(1,-4.04,.10,.97),(23,-3.04,.04,1),(47,-2.24,0,1),(60,-1.96,0,.83),(68,-1.82,0,.74),(81,-1.92,0,.81),(101,-2.14,0,1),(113,-2.31,0,.91),(128,-1.98,0,.84),(145,-2.5,0,.91),(166,-1.88,0,.97),(182,-1.04,0,1.02),(195,-.84,0,1.04),(208,-.656,0,1.045),(222,-.68,0,.963),(238,-.862,0,.95),(247,-.974,0,.95),(261,-.852,0,1),(271,-.939,0,.94),(281,-.884,0,.96),(286,-1.12,0,.94),(299,-2.39,0,.65),(309,-2.45,0,.73),(319,-2.44,0,.645),(340,-2.411,0,.675),(360,-2.31,0,.93),(383,-1.91,.05,.99),(400,-.86,.09,1),(408,-.74,.09,.98),(432,-.74,.09,.98)])
  a=interp(f,(1,-.11),(40,0),(398,0),(416,-2.4),(432,-2.7))
 else:
  x,y,z=track(f,[(1,4.45,-.1,1),(18,3.91,0,.94),(43,2.38,0,.83),(62,2.16,0,.97),(74,1.84,0,.76),(84,1.81,0,.78),(101,2.12,0,.94),(111,1.93,0,.87),(128,2.38,0,.88),(145,1.94,0,.91),(162,2.38,0,.93),(184,1.21,0,.99),(196,.97,0,1),(206,1.15,0,.99),(222,1.33,0,.95),(238,.905,0,.96),(247,.77,0,.95),(261,.87,0,1),(271,.799,0,.94),(281,.86,0,.96),(291,1.36,0,1.055),(305,1.66,-.28,1.01),(318,1.57,-1.04,1.02),(335,.87,-1.47,.79),(343,.81,-1.47,.765),(360,1.21,-1.33,.99)])
  a=interp(f,(1,3.06),(48,pi),(287,pi),(306,2.72),(326,1.84),(337,pi/2),(345,pi/2),(365,.19),(393,-.07),(432,-.29))
  if f>360:
   t=f-360;x=1.21+.052*t+.00046*t*t;y=-1.33+.015*t-.00034*t*t;z=.99
 phase=f*(.43 if not g else .52)
 bounced=.042*sin(phase)*(.15+.85*(1-ramp(f,52,66)+ramp(f,344,364)*(1 if g else 1-ramp(f,395,405))))
 if g:bounced=lerp(bounced,.083*sin((f-360)*pi/5),ramp(f,354,365))
 if not g:x-=.448*ramp(f,42,62)*(1-ramp(f,81,106))
 else:
  x+=.427*ramp(f,48,73)*(1-ramp(f,83,104))
  y-=.35*ramp(f,321,338)*(1-ramp(f,345,360))
 z-=(0 if g else .051*ramp(f,288,298)*(1-ramp(f,337,353)))
 t=ramp(f,230,245)*(1-ramp(f,278,285))
 center=interp(f,(245,-.102),(257,.064),(269,-.131),(280,-.04))
 return V((lerp(x,center+(.8052 if g else -.8052),t),y,lerp(z+bounced,.972+.052*sin((f-244)*.32),t))),a
# During a bite, use the head target and available cervical reach to
# place the body and drive the foot plants.
from functools import lru_cache
up=V((0,0,1))
offset=V((.675,0,-.078))
# Inextensible cervical spline. Solve axial reach for each profile before
# computing contact positions. Coordinates are axial, sagittal and lateral.
def basis(t):
 knots=(0,0,0,0,1,2,3,3,3,3)
 if t>=3:return [0,0,0,0,0,1]
 b=[float(x<=t<y) for x,y in zip(knots,knots[1:])]
 for k in range(1,4):
  def blend(i):
   x,y=knots[i],knots[i+k]
   return (t-x)/(y-x) if y>x else 0
  b=[blend(i)*b[i]+(1-blend(i+1))*b[i+1] for i in range(len(b)-1)]
 return b
weights=[basis(3*i/29) for i in range(30)]
segments=[[y-x for x,y in zip(u,v)] for u,v in zip(weights,weights[1:])]
axial=(0,.149,.35,.635,.831,1)
def dot6(a,b):return sum(x*y for x,y in zip(a,b))
def stride(g,f):
 phase=(f/(10 if g and f>330 else (12 if g else 14))+.09+(.19 if g else 0))*2*pi
 return sin(phase)-.21*sin(2*phase)
@lru_cache(None)
def profile(g,f):
 bind=78 if g else 64
 # Alert, reaching down, loaded, coiled, recoil, and carrying shapes.
 alert=(-.078,-.115,-.042,.176,.136,0)
 dip=(.033,.11,.24,.28,.159,0)
 pull=(-.02,-.03,.012,.067,.058,0)
 coil=(-.142,-.171,-.062,.154,.12,0)
 spring=(-.078,-.104,-.012,.198,.154,0)
 run=(-.081,-.126,-.055,.157,.112,0)
 shapes=[(1,alert),(bind-23,run),(bind-9,spring),(bind+1,dip),(81,dip),(103,pull),
         (113,run if g else pull),(125,pull if g else run),(145,run if g else pull),
         (161,pull if g else run),(178,alert),(198,coil),(214,alert),(234,coil),
         (247,alert),(262,coil),(273,alert)]
 if g:shapes.extend([(283,pull),(294,spring),(305,alert),(322,run),(330,spring),(340,dip),(344,dip),(360,run)])
 else:shapes.extend([(285,pull),(291,run),(301,spring),(317,coil),(338,dip),(354,spring),(366,alert),(392,run),(409,spring),(426,alert)])
 for (m,x),(n,y) in zip(shapes,shapes[1:]):
  if f<=n:break
 u=ramp(f,m,n)
 walk=1-ramp(f,28,45)+ramp(f,349,364)*(1 if g else 1-ramp(f,387,403))
 # The base leads the smaller adjustment just below the skull.
 flex=[lerp(a,b,u)+c*stride(g,f-i*.59)*walk for i,(a,b,c) in enumerate(zip(x,y,(.026,.04,.047,.034,.021,0)))]
 side=(.07*sin((f-398)*pi/31)*ramp(f,396,404)*(1-ramp(f,421,432)) if not g else
       -.068*sin(pi*ramp(f,343,365)))+.031*sin(.225*f+g)*ramp(f,93,123)*(1-ramp(f,265,281))
 cross=[v*side for v in (0,.37,1,.88,.32,0)]
 parts=[(dot6(w,axial)**2,dot6(w,flex)**2+dot6(w,cross)**2) for w in segments]
 lo,hi=.58,.958
 for _ in range(23):
  d=(lo+hi)*.5
  if sum(sqrt(a*d*d+b) for a,b in parts)<.957613:lo=d
  else:hi=d
 return (lo+hi)*.5,flex,cross
def reach(g,f,angle):
 c=cos(angle);z=sin(angle)
 return profile(g,f)[0]+.002+1/sqrt((c/.80)**2+(z/.566)**2)

def solve(g,f,value,vertical):
 lo,hi=(-.74,pi/2) if vertical else (-.02,2.43)
 for _ in range(24):
  a=(lo+hi)/2
  if (reach(g,f,a)*(sin(a) if vertical else -cos(a))) < (value if vertical else -value):lo=a
  else:hi=a
 return (lo+hi)/2
def bite(g,f,p,o):
 pitch=interp(f,(60,.29),(79,.26),(97,.03),(110,-.04),(123,.113),(146,-.09),(168,.025),(193,.15),(220,.03),(240,.14),(249,-.05),(271,.12),(283,.075),(290,-.27))
 q=o@yaw(pi if g else 0)@tilt(pitch)
 return p+o@V((.482 if g else -.482,0,0))-q@offset,q
@lru_cache(None)
def grainpath(f):
 p,o=blocking(f)
 if f<=160 or f>=296:return p,o
 if f>290:
  start,_=grainpath(290)
  p.z=lerp(start.z,2.71,ramp(f,290,296))
  return p,o
 # Stage the push by walking both chests under the loaf. Solve the roll's
 # inclination for the two head heights, keeping both bill pivots seated.
 angles=[]
 for g in (False,True):
  T,a=baseTorso(g,f)
  h,q=bite(g,f,p,o)
  forward=(h.x-T.x)*(-1 if g else 1)
  raised=solve(g,f,forward,False)
  initial=solve(g,f,h.z-T.z,True)
  angle=lerp(initial,raised,ramp(f,160,188))
  angles.append(angle)
 t=o.to_euler().y
 for _ in range(14):
  o=tilt(t)
  heights=[0,0]
  for g in (False,True):
   if g and f>283:continue
   T,a=baseTorso(g,f)
   h,_=bite(g,f,p,o)
   alpha=solve(g,f,(h.x-T.x)*(-1 if g else 1),False)
   alpha=lerp(angles[g],alpha,ramp(f,178,188))
   heights[g]=T.z+reach(g,f,alpha)*sin(alpha)
  dh=[heights[g]-bite(g,f,p,o)[0].z for g in (0,1)]
  if f>283:
   t=lerp(grainpath(283)[1].to_euler().y,-.36,ramp(f,283,290))
   p.z+=heights[0]-bite(False,f,p,tilt(t))[0].z
   continue
  p.z+=sum(dh)/2;t+=(dh[0]-dh[1])*.43
 return p,tilt(t)
@lru_cache(None)
def performance(g,f):
 T,a=baseTorso(g,f);front=yaw(a)@V((1,0,0))
 bind=78 if g else 64
 release=283 if g else 290
 if f<=release:
  p,o=grainpath(f)
  h,q=bite(g,f,p,o)
  if f<=bind:
   u=ramp(f,bind-(17 if g else 11),bind)
   gap=interp(f,(1,.036),(45,.054),(bind-6,.392),(bind,.25))
   q=(yaw(a)@tilt(.18+.19*ramp(f,12,49))).slerp(q,u)
   angle=interp(f,(1,1.21),(19,.88 if g else 1.14),(39,.41 if g else .78),(48,.40),(55,.55),(61,.42))
   angle-=(.046*stride(g,f)+.018*sin(f*(.52 if g else .43)))*(1-ramp(f,28,44))
   angle=lerp(angle,solve(g,f,h.z-T.z,True),u)
   dist=reach(g,f,angle)*cos(angle)
   draw=.14*ramp(f,bind-10,bind-5)*(1-ramp(f,bind-3,bind))
   stand=lerp(-2.91*front.x,h.x-front.x*(dist+draw),u)
   T.x=lerp(T.x,stand,ramp(f,17,46))
   h=T+(front*cos(angle)+up*sin(angle))*reach(g,f,angle)
  else:
   gap=.25
   angle=solve(g,f,h.z-T.z,True)
   # On passing vertical use the signed angle of the high blocking.
   if f>160:
    bp,bo=blocking(f)
    bh,_=bite(g,f,bp,bo)
    angle=lerp(solve(g,f,bh.z-T.z,True),solve(g,f,(bh-T).dot(front),False),ramp(f,160,188))
   angle-=(.046*stride(g,f)+.018*sin(f*(.52 if g else .43)))*(1-ramp(f,28,44))
   angle=lerp(angle,solve(g,f,(h-T).dot(front),False),ramp(f,178,188))
   T.x=h.x-front.x*reach(g,f,angle)*cos(angle)
   T.y=h.y
 elif not g:
  angle=interp(f,(290,performance(False,290)[-1]),(296,1.78),(303,1.98),(313,1.49),(320,1.32),(336,.62),(352,.98),(361,1.23),(379,.95),(400,.83),(410,1.12),(421,.74),(432,.87))
  angle+=.029*sin(f*.46)*ramp(f,334,367)-.048*stride(g,f)*ramp(f,356,374)*(1-ramp(f,393,402))
  pitch=interp(f,(290,-.63),(302,-.44),(313,-.04),(326,.22),(340,.32),(355,.05),(368,-.08),(397,.18),(413,.35),(428,.12))
  q=yaw(a)@tilt(pitch)@Q((1,0,0),interp(f,(400,0),(419,.53),(428,.42)))
  gap=interp(f,(290,.25),(295,.46),(304,.14),(319,.025),(341,.06),(361,.28),(392,.16),(405,.012),(426,.048))
  h=T+(front*cos(angle)+up*sin(angle))*reach(g,f,angle)
 else:
  grip=V((.81,0,.233))-(yaw(pi/2)@tilt(.253))@offset
  pickup=solve(g,342,grip.z-baseTorso(True,342)[0].z,True)
  angle=interp(f,(283,performance(True,283)[-1]),(294,1.50),(304,1.49),(316,1.04),(327,.61),(330,.63),(339,-.194),(342,pickup),(358,1.13))
  angle-=(.057*stride(g,f)+.015*sin(f*pi/5))*ramp(f,349,362)
  # Move behind the roll to take it broadside. The same path drives the feet.
  T.y=lerp(T.y,grip.y-reach(g,342,pickup)*cos(pickup),ramp(f,305,334)*(1-ramp(f,343,360)))
  T.y-=.28*ramp(f,330,337)*(1-ramp(f,338,342))
  h=T+(front*cos(angle)+up*sin(angle))*reach(g,f,angle)
  pitch=interp(f,(283, .075-grainpath(283)[1].to_euler().y),(296,-.07),(315,.36),(329,.46),(339,.253))
  q=yaw(a)@tilt(lerp(pitch,-.045+.035*sin(f*pi/5-.6),ramp(f,342,357)))
  gap=interp(f,(283,.25),(286,.43),(294,.043),(323,.05),(335,.39),(341,.387),(342,.273))
 return T,a,h,q,gap,angle
def torso(g,f):return performance(g,f)[:2]
def headpose(g,f):return performance(g,f)[2:5]


fit=[[[0.234292, 0.24581], [0.233512, 0.243359], [0.232621, 0.241042], [0.231641, 0.238815], [0.230549, 0.236698], [0.229346, 0.234693], [0.228032, 0.2328], [0.226629, 0.230995], [0.225091, 0.22928], [0.223465, 0.227676], [0.221705, 0.226161], [0.219856, 0.224713], [0.219344, 0.223376], [0.219522, 0.222128], [0.219611, 0.22097], [0.219633, 0.219878], [0.219566, 0.218943], [0.219411, 0.218319], [0.219165, 0.218586], [0.218831, 0.21901], [0.218408, 0.219344], [0.218185, 0.219566], [0.218809, 0.219722], [0.219566, 0.219789], [0.220636, 0.219767], [0.221794, 0.219678], [0.223064, 0.219477], [0.224401, 0.220057], [0.225827, 0.221928], [0.227341, 0.223666], [0.228968, 0.225314], [0.230661, 0.226829], [0.232465, 0.228255], [0.234381, 0.229547], [0.236386, 0.23075], [0.23848, 0.231842]], [[0.234292, 0.24581], [0.233512, 0.243359], [0.232621, 0.241042], [0.231641, 0.238815], [0.230549, 0.236698], [0.229346, 0.234693], [0.228032, 0.2328], [0.226629, 0.230995], [0.225091, 0.22928], [0.223465, 0.227676], [0.221705, 0.226161], [0.219856, 0.224713], [0.219344, 0.223376], [0.219522, 0.222128], [0.219611, 0.22097], [0.219633, 0.219878], [0.219566, 0.218943], [0.219411, 0.218319], [0.219165, 0.218586], [0.218831, 0.21901], [0.218408, 0.219344], [0.218185, 0.219566], [0.218809, 0.219722], [0.219566, 0.219789], [0.220636, 0.219767], [0.221794, 0.219678], [0.223064, 0.219477], [0.224401, 0.220057], [0.225827, 0.221928], [0.227341, 0.223666], [0.228968, 0.225314], [0.230661, 0.226829], [0.232465, 0.228255], [0.234381, 0.229547], [0.236386, 0.23075], [0.23848, 0.231842]], [[0.2731, 0.27163], [0.273122, 0.271741], [0.273033, 0.271741], [0.272833, 0.27163], [0.272766, 0.271608], [0.272788, 0.271719], [0.272699, 0.271719], [0.272499, 0.271608], [0.272476, 0.27163], [0.272476, 0.271741], [0.272387, 0.271741], [0.272187, 0.27163], [0.272209, 0.271719], [0.272209, 0.27183], [0.272098, 0.27183], [0.271897, 0.271719], [0.271964, 0.271853], [0.271964, 0.271964], [0.271875, 0.271964], [0.271674, 0.271853], [0.271786, 0.272053], [0.271786, 0.272142], [0.271674, 0.272142], [0.271541, 0.272075], [0.271652, 0.272276], [0.271652, 0.272387], [0.271541, 0.272365], [0.271452, 0.272365], [0.271563, 0.272565], [0.271563, 0.272655], [0.271452, 0.272655], [0.271429, 0.272677], [0.271541, 0.272877], [0.271541, 0.272966], [0.271429, 0.272944], [0.271474, 0.273033]]]
def wingpoint(g,j,f):
 T,a=torso(g,f)
 R=yaw(a)
 near=(j==(-1 if g else 1))
 A=T+R@V((.265,j*.406,.115))
 beat=sin(f*(.64 if g else .55))
 openw=interp(f,(1,.07),(28,.19),(44,.095),(66,.43),(83,.16),(100,.11),(132,.215),(165,.12),(184,.88 if not near else .07),(222,.78 if not near else .11),(245,.93),(280,.84),(296,.95),(322,.16 if g else .66),(350,.11 if g else .48),(368,.39),(399,.06),(432,.08))
 # tips splay to side and fan up
 D=R@V((-.97+.64*openw,j*(.05+openw*.74),.045+openw*(.24+.86*beat)))
 if near and g and 176<f<240:D.z-=.13*sin((f-176)*pi/64)
 if not g and near:
  u=ramp(f,168,195)*(1-ramp(f,211,239))
  gray,_=torso(True,f)
  normal=V((-.7071/.8,.7071/.49,0)).normalized()
  goal=gray+V((-.8*.70710678,.49*.70710678,0))+normal*.148
  D=D.lerp(goal-A,u)+V((0,.52*sin(u*pi),.16*sin(u*pi)))
 return A,D
def step(g,j,f):
 # staggered foot plants, sampled at midstance
 half=6 if g else 7
 tick=f-360+(0 if j==1 else half);k=tick//(2*half);frac=(tick%(2*half))/(2*half)
 def plant(k):
  fr=360+k*2*half-(0 if j==1 else half)+half*.49
  c,a=torso(g,fr)
  return c+yaw(a)@V((-.055,.176*j,0)),a
 prev,a=plant(k);nxt,t=plant(k+1);p=prev.lerp(nxt,ramp(frac,.5,1))
 p.z=.13*sin(pi*max(0,frac*2-1))*min(1,(prev-nxt).length*20)
 return p,lerp(a,t,ramp(frac,.5,1))+j*.125
def act(g,f):
 root,po,A=birds[g]
 T,a=torso(g,f);R=yaw(a)
 qpose(po['Torso'],f,T,R)
 h,q,gap=headpose(g,f)
 qpose(po['Head'],f,h,q)
 for n,j in [('Jaw',1),('Top',-1)]:
  opening=gap
  if (78 if g else 64)<=f<=(283 if g else 290) or (g and f>=342):
   carry=g and f>=342
   rel=(yaw(torso(g,f)[1]) if carry else grainpath(f)[1]@yaw(pi if g else 0)).inverted()@q
   t=min(34.999,max(0,19+rel.to_euler().y/.02));idx=int(t)
   table=fit[2 if carry else int(g)]
   opening=lerp(table[idx][j==1],table[idx+1][j==1],t-idx)
  pose(po[n],f,(.221,0,-.078),(0,opening*j,0))
 scale(po['Blink'],(1,1,interp(f,*[(k+da,v) for k in ([31,89,150,213,275,320,369,411] if g else [16,73,137,189,258,301,328,398,419])for da,v in [(-3,1),(0,.064),(3,1)]])),f)
 move(po['Blink'],(0,0,.062),f)
 pose(po['Crest'],f,(-.028,0,.279),(0,.22*sin(.41*f+int(g)),0))
 pose(po['Fan'],f,(-.645,0,.161),(0,.16*sin(.41*f),.23*sin(.38*f)),)
 # Embed the equal-length spline below the two feather shells.
 angle=performance(g,f)[-1]
 along=(h-T).normalized();normal=up*cos(angle)-(R@V((1,0,0)))*sin(angle)
 lateral=R@V((0,1,0))
 d,flex,cross=profile(g,f)
 root=h-along*(d+.13)
 pts=[root+along*(d*t)+normal*y+lateral*z for t,y,z in zip(axial,flex,cross)]
 for j,p in enumerate(pts):move(po['N'+str(j)],p,f)
 for j in sign:
  J=str(j)
  foot,fa=step(g,j,f)
  pose(po['Foot'+J],f,foot,(0,0,fa))
  hock=T+R@V((-.11,.17*j,-.268))
  ankle=foot+V((0,0,.084))
  stretch(po['Leg'+J],f,ankle,hock-ankle)
  org,D=wingpoint(g,j,f)
  wr=D.to_track_quat('X','Z')
  qpose(po['Wing'+J],f,org,wr)
  scale(po['Wing'+J],(D.length,1,1),f)
  scale(po['Cuff'+J],.01+.99*(ramp(f,170,193)*(1-ramp(f,216,240)) if not g and j==1 else 0),f)
  if not g and j==1 and 194<=f<=212:
   # Keep the spherical wrist tessellation aligned with the contact normal while the quills swivel.
   pad=s.objects['FlourWrist1'];pad.rotation_mode='QUATERNION'
   key(pad,'rotation_quaternion',wr.inverted() if 195<=f<=211 else Q(),f)
  po['Cuff'+J].rotation_mode='QUATERNION';key(po['Cuff'+J],'rotation_quaternion',wr,f)
  move(po['Cuff'+J],org+D*.992 if not(195<=f<=211 and not g and j==1) else org+D,f)
for f in range(1,433):
 for g in [False,True]:act(g,f)
 p,q=grainpath(f)
 if f<=32:q=q@Q((1,0,0),-2*pi*2*ramp(f,1,32))
 if f>=342:
  h,d,_=headpose(True,f);p=h+d@V((.675,0,-.078));q=yaw(torso(True,f)[1]-pi/2)
 qpose(loaf,f,p,q)

col('SET_September')
sand=mat('Sand','DA9757',fiber=5);earth=mat('Ochre','B46A3E',fiber=15);hay=mat('Straw','FFD36D')
leaf=mat('Meadow','839948',fiber=5);dark=mat('Cypress','315F58');olive=mat('Avocado','A9BC44');green=mat('Tea','5A983F');teal=mat('Pine','448274')
mtn=mat('Hills','75ADB0',glow=.11);far=mat('Silhouette','94BFC3',glow=.26)
red=mat('Terracotta','CD4930',fiber=14);timber=mat('Cedar','85422A',fiber=10);pine=mat('Split rail','B96934',fiber=12)
straw=mat('Wicker','DC8834');honey=mat('Willow','FFBD53');scarlet=mat('Poppy','F53B22');cloud=mat('Cloud','FFF0CD',glow=.68)
sky=mat('Sky','7ACFEE',glow=1.1)
def cube(p,n,l,r,m,rot=None,bev=.024):
 d=mesh(n,[(x*r[0],y*r[1],z*r[2])for x in sign for y in sign for z in sign],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],m,False)
 o=obj(n,d,p,l)
 if rot:o.rotation_euler=rot
 if bev:
  md=o.modifiers.new('Round','BEVEL');md.width=bev;md.segments=3
 return o
cube(None,'Field',(0,0,-.145),(40,34,.145),sand,bev=0)
cube(None,'Horizon',(0,-33,8),(55,.12,25),sky,bev=0)
for j in range(18):
 x=U(-26,26);y=U(-29,-20)
 ball(None,'Ridge',(x,y,-.3),(U(4,9),4,U(2.6,5)),C([mtn,far]),N=32)
for x,z in [(-9,6),(2,7),(12,5),(-23,4),(23,7)]:
 for j in range(7):ball(None,'Cumulus',(x+U(-3,3),-26,z+U(-.3,.45)),(U(1,3),.7,U(.46,1.25)),cloud)
for j in range(28):
 x=U(-23,23);y=U(-17,-8)
 ball(None,'Orchard',(x,y,0),(U(2,6),4,U(.6,2.4)),C([leaf,olive,teal,green]))
 if abs(x)>1.7:
  h=U(1.35,3.1);ball(None,'Tree',(x,y,h),(.62,.74,h*.87),C([green,teal,dark]),N=20)
  rod(None,'Trunk',(x,y,0),(x,y,h),.15,timber)
for x in [-6.3,5.5,11.4]:
 p=obj('Orchard tree',l=(x,-4.9,0))
 rod(p,'Bark',(0,0,0),(.2,0,2.5),.23,timber)
 for j in range(18):
  l=(U(-1.16,1.16),U(-.7,.7),U(1.95,3.9));ball(p,'Crown',l,(.93,.88,.88),C([olive,leaf,green]))
 for j in range(19):ball(p,'Apple',(U(-1.24,1.24),U(.82,1.28),U(2.35,3.94)),.095,C([red,sunset]),N=12)
# distant mill
mill=obj('Mill',l=(2.64,-8.6,0))
cube(mill,'Mill walls',(0,0,1.68),(.93,.8,1.7),ivory,bev=.13)
for j in sign:
 cube(mill,'Tiles',(j*.62,0,3.74),(.85,1.05,.115),red,(0,j*.667,0))
 cube(mill,'Window',(j*.52,.81,2.52),(.14,.08,.26),dark)
wheel=obj('Sails',None,mill,(0,1.23,3.13))
for i in range(4):
 p=obj('Vane',None,wheel);p.rotation_euler.y=i*pi/2
 cube(p,'Spar',(0,0,1),(.05,.047,1.03),timber)
 cube(p,'Linen',(.185,0,1.29),(.15,.032,.65),cream)
 for k in range(4):cube(p,'Rib',(.17,.04,.7+k*.398),(.179,.02,.018),pine,bev=.01)
ball(wheel,'Hub',(0,.03,0),.2,red)
rot(wheel,(0,0,0),1);rot(wheel,(0,4.4,0),432)
for j in range(-9,10):
 x=j*1.88+.31
 cube(None,'Fence',(x,-3.42,.52),(.096,.11,U(.5,.66)),pine,(0,U(-.09,.09),0),.047)
 for z in [.38,.815]:cube(None,'Rail',(x+.94,-3.56,z),(.968,.057,.069),pine,(0,U(-.022,.022),0))
 for z in [.4,.84]:ball(None,'Nail',(x,-3.316,z),.035,timber,N=10)
# wicker basket lying on its side, opening toward the path
basket=obj('Lunch basket',l=(-2.43,-1.84,.538))
basket.rotation_euler=(0,1.64,.66)
for k in range(12):
 a=k*.069;r=.39+.16*k/11
 tube(basket,'Weave',[(r*cos(i*pi/14),r*sin(i*pi/14),a+.017*cos(i*pi)) for i in range(29)],.041,straw if k%2 else honey)
for j in range(20):
 t=j*pi/10
 rod(basket,'Rib',(.391*cos(t),.391*sin(t),-.02),(.55*cos(t),.55*sin(t),.767),.026,crust)
ball(basket,'Base',(0,0,0),(.413,.413,.038),timber)
tube(basket,'Handle',[(.53*cos(j*pi/16),0,.72+.62*sin(j*pi/16))for j in range(17)],.035,pine)
# pebbles, chaff, blades and flowers, combined into meshes by material
def batch(n,parts):
 by={}
 for l,r,m,angles in parts:
  vs,fs=by.setdefault(m,([],[]));k=len(vs)
  d=sphere(m,10);q=Euler(angles).to_quaternion()
  vs.extend(V(l)+q@(v.co*V(r))for v in d.vertices)
  fs.extend(tuple(v+k for v in face.vertices) for face in d.polygons)
 for m,(vs,fs) in by.items():obj(n,mesh(n,vs,fs,m))
bits=[]
def dab(l,r,m,ang=(0,0,0)):bits.append((l,r,m,ang))
for i in range(540):
 x=U(-9,12);y=U(-2.1,2.3)
 if abs(y)<.76 and U(0,1)<.67:continue
 r=U(.012,.057)
 dab((x,y,0),(1.5*r,r,.45*r),C([hay,earth,straw,timber]),(0,0,U(-3,3)))
for j in range(540):
 x=U(-13,14);y=C([U(-4.7,-2),U(2.22,4.2)])
 h=U(.13,.6)
 if y>0:h*=.64
 dab((x,y,.015),(.59,.5,h*.3),leaf)
 for k in range(5):
  dab((x+U(-.16,.16),y,h*.36),(.043,.059,h*.66),C([green,olive,leaf]),(0,U(-1,1),U(-1,1)))
 if j%3==1:
  z=h+.14;dab((x,y,z*.5),(.018,.018,z*.51),green)
  pet=C([white,scarlet,warm])
  for k in range(5):
   t=k*2*pi/5;dab((x+.083*cos(t),y,z+.083*sin(t)),(.078,.043,.052),pet,(0,-t,0))
  dab((x,y+.035,z),(.056,.046,.056),warm)
for j in range(450):
 x=U(-11,13);y=U(-6,-3.95);h=U(.64,1.19)
 dab((x,y,h*.5),(.014,.018,h*.52),straw)
 dab((x,y,h),(.063,.044,.215),C([warm,honey,hay]),(0,U(-.27,.27),0))
batch('Verge',bits)
# airborne pollen and timed dirt kicked up by webbed feet
for j in range(38):
 l=V((U(-5,7),U(-2.9,-1.7),U(.25,3.5)))
 o=ball(None,'Mote',l,U(.006,.019),glint,N=8);move(o,l,1);move(o,l+V((2,0,.75)),432)
for i,(f,x,y) in enumerate([(69,-2,0),(82,1.8,0),(134,2.1,0),(160,-2.23,0),(207,.97,0),(245,-1,0),(273,.85,0),(298,-2.43,0),(312,.5,0),(370,1.7,-1.24),(395,3.4,-1.4),(408,-.78,0)]):
 for k in range(8):
  t=f+rng.randint(0,3);a=V((x+U(-.22,.22),y+U(.06,.31),.014));D=V((U(-.51,.51),U(-.19,.32),0));sz=U(.013,.038)
  o=ball(None,'Chaff',a,.01,C([honey,hay,earth]),N=8)
  for dt,v,sc in [(0,a,0),(5,a+D*.5+V((0,0,U(.07,.27))),sz),(12,a+D,0)]:move(o,v,t+dt);scale(o,sc,t+dt)
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.73,1,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.62
def lamp(n,loc,energy,color,size,kind='AREA'):
 d=b.data.lights.new(n,kind);o=obj(n,d,l=loc);o.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler()
 d.energy=energy;d.color=color
 if kind=='SUN':d.angle=size
 else:d.shape='DISK';d.size=size
lamp('Afternoon',(5,-4,6),3.95,(1,.82,.54),.16,'SUN')
lamp('Window',(-3,5,7),420,(1,.89,.8),7)
lamp('Rim',(1,-3,4.5),690,(1,.68,.36),4)

# Hand-keyed loose down. Each quill follows a short lift and settles outside the fight.
for j,(f,x,z) in enumerate([(207,.19,1.15),(241,.05,1.19),(250,-.11,1.22),(266,.23,1.15),(275,.23,1.3),(297,-2.19,.83),(302,-2.35,.73)]):
 host=obj('Loose down')
 m=cream if j%2==0 else grey
 ball(host,'Plume',(.04,0,0),(.119,.015,.039),m,N=16)
 rod(host,'Shaft',(-.117,.015,0),(.12,.015,0),.005,white,10)
 direction=1 if j%2 else -1
 for k in range(51):
  t=k/50;h=1-(1-min(1,t*3.7))**2
  a=f+k
  move(host,(x+direction*(1.07*h+.5*t+.12*sin(t*13)),.56+.53*t,z+1.21*h-(z+1.17)*t*t),a)
  rot(host,(t*4,2*pi*t+.41*sin(13*t),.56*sin(11*t)),a)
  scale(host,ramp(k,0,4)*(1-ramp(k,43,50)),a)

col('CAM_Harvest')
cuts=[1,49,109,169,241,313,385,433]
def view(i,f):
 u=(f-cuts[i])/(cuts[i+1]-cuts[i]-1)
 if i==0:return (0,-.17,1.26),(.29-.31*u,1,.315-.12*u),12.05-4.74*u,43
 if i==1:return (0,0,interp(f,(49,1.13),(70,.788),(80,.769),(104,1.34))),(-.15+.21*u,1,.163),6.56+.50*u,58
 if i==2:return (grainpath(f)[0].x*.3,0,1.224),(.17-.26*u,1,.017),8.08-.47*u,45
 if i==3:return (.027,.11,1.82+.19*sin(pi*u)),(-.21+.58*u,1,.17+.11*sin(pi*u)),6.02-.95*sin(pi*u),58
 if i==4:return (interp(f,(241,0),(278,0),(304,-.36)),0,1.55+.29*ramp(f,279,290)*(1-ramp(f,296,310))),(.24-.369*u,1,.204),6.51+1.45*ramp(f,280,295),48
 if i==5:return (interp(f,(313,-.22),(338,.30),(349,.56),(384,2.23)),-.41,interp(f,(313,1.34),(333,1.21),(346,1.24),(363,1.69))),(-.30-.3*u,1,.15+.13*sin(pi*u)),7.37-.81*sin(pi*u)+.73*u,49
 return (1.56+1.08*sin(pi*u)-2.94*u,-.48,1.43),(.045-.48*u,1,.223),10.46-4.62*ramp(f,403,432),43
for i in range(7):
 n='S%02d_'%(i+1)+['Spill','Bite','Tug','Push','Feint','Snatch','Gone'][i]
 d=b.data.cameras.new(n);o=obj(n,d);mk=s.timeline_markers.new(n,frame=cuts[i]);mk.camera=o
 if i==0:s.camera=o
 d.dof.use_dof=True;d.dof.aperture_fstop=.50 if i in (0,6,5) else .40;d.clip_start=.05
 for f in range(cuts[i],cuts[i+1]):
  aim,direction,w,lens=view(i,f);dist=w*lens/36;offset=V(direction).normalized()*dist
  pose(o,f,V(aim)+offset,(-offset).to_track_quat('-Z','Y').to_euler())
  d.lens=lens;d.dof.focus_distance=dist-.14;d.dof.keyframe_insert(data_path='focus_distance',frame=f)
s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.max_bounces=3;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True;s.cycles.device='GPU';s.render.use_persistent_data=True
s.frame_set(1)
for screen in b.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   ar.spaces.active.region_3d.view_perspective='CAMERA';ar.spaces.active.overlay.show_overlays=False;ar.spaces.active.shading.color_type='MATERIAL'
  if ar.type=='FILE_BROWSER' and ar.spaces.active.params:ar.spaces.active.params.directory=b'//'
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not dest.exists()
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print('Saved',len(s.objects),flush=True)

