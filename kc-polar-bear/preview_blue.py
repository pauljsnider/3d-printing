import bpy as b,os
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=14
s.cycles.use_denoising=True
s.render.resolution_x=900
s.render.resolution_y=1200
s.render.resolution_percentage=100
s.world=b.data.worlds.new('Night')
s.world.color=(.055,.06,.09)
for name,color in [('Fur',(.85,.85,.82)),('Ends',(.008,.107,.72)),('Collar',(.008,.107,.72)),('Details',(.006,.005,.007))]:
 b.ops.wm.stl_import(filepath=os.path.abspath(name+'.stl'),global_scale=.001)
 o=b.context.object
 m=b.data.materials.new(name)
 m.diffuse_color=(*color,1)
 o.data.materials.append(m)
 b.ops.object.shade_smooth_by_angle()
b.ops.mesh.primitive_plane_add(size=60)
m=b.data.materials.new('Slate')
m.diffuse_color=(.025,.052,.1,1)
b.context.object.data.materials.append(m)
def aim(o):o.rotation_euler=(Vector((0,0,.062))-o.location).to_track_quat('-Z','Y').to_euler()
for p,e in [((-.09,-.09,.16),.34),((.08,.06,.12),.68),((.1,-.1,.05),.035)]:
 b.ops.object.light_add(type='AREA',location=p)
 l=b.context.object;l.data.energy=e;l.data.size=.06;aim(l)
b.ops.object.camera_add(location=(.055,-.237,.148))
c=s.camera=b.context.object;aim(c);c.data.lens=54
s.render.filepath='//Blue.png'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Blue.blend'))
b.ops.render.render(write_still=True)
