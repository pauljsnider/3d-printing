import bpy as b, math,random,os,sys
from math import sin,cos,pi
from mathutils import Vector
random.seed(7)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=12
S.cycles.use_denoising=True
S.render.resolution_x=1300
S.render.resolution_y=1700
S.render.resolution_percentage=100
S.view_settings.look='AgX - Medium High Contrast'
S.world=b.data.worlds.new('Night')
S.world.color=(.022,.037,.085)
def mat(name,c,r=.5):
 m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
 return m
def grain(m,scale,d,warp):
 t=m.node_tree
 def node(k):return t.nodes.new('ShaderNode'+k)
 def link(a,j,c,i):t.links.new(a.outputs[j],c.inputs[i])
 a=node('TexCoord');w=node('TexNoise');w.inputs['Scale'].default_value=3
 link(a,'Object',w,0)
 v=node('VectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(warp,)*3
 link(w,1,v,0);link(a,'Object',v,2)
 u=node('VectorMath');u.operation='MULTIPLY';u.inputs[1].default_value=scale;link(v,0,u,0)
 n=node('TexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=3
 link(u,0,n,0)
 h=node('Bump');h.inputs['Distance'].default_value=d;h.inputs['Strength'].default_value=.66
 link(n,0,h,'Height');link(h,0,t.nodes.get('Principled BSDF'),'Normal')
 return n
ice=mat('Carved ivory',(.85,.86,.82));grain(ice,(34,34,4),.048,.235)
red=mat('Cardinal wool',(.53,.004,.019),.79);grain(red,(170,170,150),.009,0)
black=mat('Onyx',(.006,.005,.009),.24)
ear=mat('Ear shadow',(.24,.19,.19))
claw=mat('Horn',(.046,.035,.037),.38)
rock=mat('Basalt',(.055,.067,.105),.75);grain(rock,(10,10,17),.12,.16)
def finish(o,m,name):
 o.name=name;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def ball(p,s,m=ice,name='Polar bear',rot=(0,0,0)):
 b.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=p,rotation=rot)
 o=b.context.object;o.scale=s
 return finish(o,m,name)
def mesh(name,v,f,m,sub=0):
 a=b.data.meshes.new(name);a.from_pydata(v,[],f);a.update()
 o=b.data.objects.new(name,a);S.collection.objects.link(o)
 if sub:o.modifiers.new('Soft edges','SUBSURF').levels=sub
 return finish(o,m,name)
def skin(name,rows,m,sub=2,loop=False):
 n=len(rows[0]);k=len(rows)
 f=[(i*n+j,i*n+(j+1)%n,((i+1)%k)*n+(j+1)%n,((i+1)%k)*n+j) for i in range(k if loop else k-1) for j in range(n)]
 if not loop:f.extend([tuple(reversed(range(n))),tuple(range(n*(k-1),n*k))])
 return mesh(name,sum(rows,[]),f,m,sub)
def loft(data):
 return skin('Form',[[(x+a*cos(i*pi/24),y+c*sin(i*pi/24),z) for i in range(48)] for z,x,y,a,c in data],ice)
def line(name,pts,r,m):
 a=b.data.curves.new(name,'CURVE');a.dimensions='3D';a.bevel_depth=r;a.bevel_resolution=4;a.use_fill_caps=True
 q=a.splines.new('BEZIER');q.bezier_points.add(len(pts)-1)
 for h,(x,y,z,w) in zip(q.bezier_points,pts):
  h.co=(x,y,z);h.handle_left_type=h.handle_right_type='AUTO';h.radius=w
 o=b.data.objects.new(name,a);S.collection.objects.link(o);a.materials.append(m)
 return o
body=loft([(1.22,0,.1,.18,.22),(1.5,0,.1,.67,.62),(2.1,0,.08,.82,.82),(2.7,0,0,.76,.78),(3.22,0,0,.66,.67),(4,0,.01,.76,.73),(4.52,0,0,.71,.69),(4.9,0,-.05,.56,.58),(5.32,0,-.14,.45,.47),(5.76,0,-.24,.455,.45),(6.04,0,-.29,.45,.45),(6.32,0,-.32,.36,.36),(6.46,0,-.34,.14,.15)])
ball((0,-.63,6.005),(.309,.413,.242),rot=(.08,0,0))
ball((0,-.677,6.135),(.26,.35,.177),rot=(.26,0,0))
ball((0,.82,1.85),(.202,.17,.32),rot=(-.29,0,0))
for s in (-1,1):
 ball((s*.377,-.24,6.277),(.123,.092,.147),rot=(0,s*.53,0))
 loft([(0,s*.56,.17,.265,.29),(.32,s*.56,.16,.31,.365),(.72,s*.54,.15,.26,.32),(1.14,s*.514,.12,.338,.423),(1.68,s*.47,.1,.415,.608),(2.1,s*.411,.12,.467,.68),(2.57,s*.36,.09,.34,.49),(2.81,s*.32,.065,.16,.26)])
 ball((s*.59,-.159,.185),(.318,.594,.224),rot=(.08,0,.1*s))
 loft([(3.22,.79*s,-.22,.166,.17),(3.34,.8*s,-.128,.31,.35),(3.64,.8*s,-.012,.344,.39),(4.09,.741*s,.025,.31,.402),(4.47,.613*s,.006,.296,.376),(4.78,.48*s,-.027,.18,.226)])
 ball((s*.816,-.545,3.509),(.267,.654,.268),rot=(-.11,0,.03*s))
 ball((s*.847,-1.067,3.52),(.296,.342,.206),rot=(.28,0,0))
 for j in range(-2,3):
  ball((s*.847+j*.103,-1.306+.022*j*j,3.455),(.079,.154,.118),rot=(.39,0,0))
  ball((s*.638+j*.119,-.647+.025*j*j,.126),(.091,.19,.143))
b.ops.object.select_all(action='SELECT')
for o in list(S.objects):
 b.context.view_layer.objects.active=o
 for mod in list(o.modifiers):b.ops.object.modifier_apply(modifier=mod.name)
 o.select_set(True)
b.context.view_layer.objects.active=body;b.ops.object.join()
body.name='Kansas City • polar bear'
body.data.remesh_voxel_size=.017
b.ops.object.voxel_remesh()
mod=body.modifiers.new('Sculpt','SMOOTH');mod.factor=.83;mod.iterations=17
b.ops.object.modifier_apply(modifier=mod.name)
for v in body.data.vertices:v.co.z=max(0,v.co.z)
for f in body.data.polygons:f.use_smooth=True
print('Dimensions',body.dimensions,flush=True)
for s in (-1,1):
 ball((s*.404,-.308,6.294),(.071,.034,.091),ear,'Ear inset',(0,s*.59,s*.35))
 ball((s*.222,-.677,6.203),(.048,.043,.037),black,'Eye')
 for j in range(-2,3):
  for x,y,z in [(s*.847+j*.103,-1.423+.022*j*j,3.443),(s*.638+j*.119,-.80+.025*j*j,.15)]:
   line('Curved claw',[(x,y+.046,z,1),(x,y-.026,z-.039,.87),(x,y-.052,z-.121,.09)],.032,claw)
skin('Nose',[[(a*cos(i*pi/18),y+c*sin(i*pi/18),z) for i in range(36)] for z,y,a,c in [(6.044,-1.031,.04,.034),(6.135,-1.028,.14,.071),(6.2,-1.005,.122,.068),(6.208,-.983,.07,.041)]],black)
line('Lip',[(x,-1.02+2.7*x*x,5.939-1.76*x*x,1-17*x*x) for x in [-.208,-.156,-.09,0,.09,.156,.208]],.014,claw)
line('Philtrum',[(0,-1.042,6.08,1),(0,-1.042,6,.9),(0,-1.02,5.94,.6)],.011,claw)
for k in range(3):
 rows=[]
 for j in range(24):
  t=j*pi/12
  row=[]
  for i in range(96):
   a=i*pi/48;f=max(0,-sin(a))**3
   r=.588-.032*k+.07*cos(t)+.033*f+.009*sin(7*a+k)
   row.append((r*cos(a),-.11+(r+.024)*sin(a),5.025+.102*k+.119*sin(t)-(.177+.049*k)*f+.043*cos(a+k)))
  rows.append(row)
 skin('Wrapped wool',rows,red,2,True)
def ribbon(u,t,k):
 x=.089-.218*t+.2*u if not k else .136+.095*t+.195*u
 z=4.94-t*(2.41 if not k else 1.097)-.049*u*t+.008*sin(12*u)
 y=-.727-.102*t-.064*sin(2*pi*t)-.037*cos(u*10+.56*sin(t*6))-.146*k
 return x,y,z
for k in range(2):
 rows=[]
 for i in range(49):
  t=i/48
  rows.append([(x,y+d,z) for d,idx in [(-.029,range(49)),(.029,reversed(range(49)))] for x,y,z in [ribbon(j/24-1,t,k) for j in idx]])
 skin('Pleated scarf',rows,red)
 for i in range(33):
  x,y,z=ribbon(i/16-1,1,k);h=random.uniform(.1,.175)
  line('Tassel',[(x,y,z+.026,1),(x+.006,y-.01,z-h*.6,.84),(x+random.uniform(-.015,.015),y-.02,z-h,.58)],.008,red)
ball((.107,-.815,4.94),(.283,.179,.157),red,'Knot')
angles=[i*pi/17 for i in range(34)]
rs=[random.uniform(.93,1.08) for a in angles]
base=skin('Stone plinth',[[(1.78*r*w*cos(a),1.41*r*w*sin(a)-.12,z+random.uniform(-d,d)) for a,r in zip(angles,rs)] for z,w,d in [(-.31,1,0),(-.22,1,.058),(-.047,.952,.048),(.002,.874,0)]],rock,0)
for f in base.data.polygons:f.use_smooth=False
bev=base.modifiers.new('Chips','BEVEL');bev.width=.023;bev.segments=3
b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.29))
finish(b.context.object,mat('Midnight',(.017,.03,.07),.36),'Floor')
b.ops.mesh.primitive_cylinder_add(vertices=128,radius=20,depth=46)
finish(b.context.object,mat('Velvet',(.008,.021,.056),.94),'Cyclorama')
S.view_settings.exposure=-.85
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(p,t,c,e,size):
 b.ops.object.light_add(type='AREA',location=p)
 o=b.context.object;aim(o,t);o.data.color=c;o.data.energy=e;o.data.shape='DISK';o.data.size=size
light((-4,-5,9),(0,0,4),(1,.877,.753),1060,4)
light((5,-4,5),(0,0,3),(.36,.49,1),670,4)
light((-3,3,6),(0,0,3),(.113,.5,1),940,3)
light((3,3,7),(0,0,4),(.69,.32,1),775,2.4)
light((-4,-2,1),(0,0,1),(.12,.15,1),230,2)
light((0,5,4),(0,5,0),(.11,.39,1),1150,5)
b.ops.object.camera_add()
cam=S.camera=b.context.object;cam.data.lens=62
def render(name,p):
 cam.location=p;aim(cam,(0,-.15,3.045))
 S.render.filepath=b.path.abspath('//'+name+'.png')
 b.ops.render.render(write_still=True)
b.context.preferences.filepaths.save_version=0
cam.location=(6,-13,3.64)
aim(cam,(0,-.15,3.045))
S.render.filepath='//Portrait.png'
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA'
   area.spaces.active.overlay.show_overlays=False
b.context.view_layer.objects.active=body
b.ops.object.select_all(action='DESELECT')
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('KC Polar Bear.blend'))
render('Portrait',(6,-13,3.64))
S.render.resolution_percentage=80
render('Reverse',(-8,11.9,4.7))
for o in S.objects:
 o.select_set(o.type in {'MESH','CURVE'} and o.name not in {'Floor','Cyclorama'})
b.ops.object.convert(target='MESH')
b.ops.export_scene.gltf(filepath=os.path.abspath('KC Polar Bear.glb'),use_selection=True,export_apply=True)
