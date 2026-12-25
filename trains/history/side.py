import numpy as np,trimesh as t, shapely as s,glob,zipfile,json
t.Trimesh.__sub__=lambda a,b:t.boolean.difference([a,b])
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
def ex(p,h,z=0):return t.creation.extrude_polygon(p,h,engine='earcut').apply_translation([0,0,z])
def box(x,y,z,a,b,c):return t.creation.box([a,b,c]).apply_translation([x,y,z+c/2])
def cyl(r,h,z=0,x=0,y=0):return t.creation.cylinder(r,h,sections=64).apply_translation([x,y,z+h/2])
def union(*p):return t.boolean.union(p)
def dshaft(r,l,flat):
 return ex(s.Point(0,0).buffer(r).intersection(s.box(-5,-flat,5,5)),l)
def deck(name):
 p=s.box(-55,-14,55,14).buffer(2)
 base=ex(p,5.6)
 for x in [-36,36]:
  for y in [-9,9]:
   b=box(x,y,5,14,3,12.6)
   hole=cyl(2.85,6,-3).apply_transform(t.transformations.rotation_matrix(np.pi/2,[1,0,0])).apply_translation([x,y,13.8])
   b=b-hole
   base=union(base,b)
 base=union(base,box(-50,0,5,12,12,4),cyl(2.4,6,8.4,-50))
 # Rear receiver wall and side skirts
 rear=box(56.2,0,5,1.6,14,9.6)-box(56.2,0,9,4,6.8,3.4)
 base=union(base,rear,*[box(0,y,5,52,2.4,9.4) for y in (-14.8,14.8)])
 letters=s.Polygon()
 for path in TextPath((0,0),name,size=20,prop=FontProperties(family='DejaVu Sans',weight='bold')).to_polygons():
  letters=letters.symmetric_difference(s.Polygon(path))
 x,y,u,v=letters.bounds
 letters=s.affinity.translate(letters,-(x+u)/2,-(y+v)/2)
 letters=s.affinity.scale(letters,36/(u-x),10/(v-y),origin=(0,0))
 ink=t.util.concatenate([ex(poly,.8) for poly in letters.geoms])
 ink.apply_transform(t.transformations.rotation_matrix(-np.pi/2,[1,0,0])).apply_translation([0,15.2,7.2])
 ink=t.util.concatenate([ink,ink.copy().apply_transform(t.transformations.rotation_matrix(np.pi,[0,0,1]))])
 return base-ink,ink
wheel=cyl(7.2,4.6)-dshaft(2.53,6,1.94).apply_translation([0,0,-.5])-(cyl(6,1.2,3.8)-cyl(3.9,2,3.6))
axle=dshaft(2.4,31.6,1.8).apply_transform(t.transformations.rotation_matrix(np.pi/2,[1,0,0])).apply_translation([0,15.8,1.8])
cap=cyl(4.6,2.4)-cyl(2.53,4,-1)
def bar(w):
 a=[(0,3),(9,3),(18,3),(19,4.65),(20.8,4.65),(20.8,2.9),(23,2.9),(23,w),(24,w),(27,2.45),(27,1.1),(9,1.1),(8,0)]
 p=s.Polygon(a+[(x,-y) for x,y in a[-2::-1]]).union(s.Point(0,0).buffer(5.6)).difference(s.Point(0,0).buffer(2.75))
 return ex(p,2.4)
parts=[]
for name,y,col in [('Will',95,2),('Max',145,1)]:
 base,ink=deck(name)
 parts.append((name,115,y,[(base,col),(ink,3)]))
for i in range(8):parts.append(('Wheel',47+19*i,55,[(wheel,3)]))
for i in range(4):
 parts.append(('Axle',70+15*i,222,[(axle,3)]))
 parts.append(('Retainer',143+13*i,222,[(cap,3)]))
 parts.append(('Drawbar '+('standard' if i<2 else 'easy fit'),24+i*42,185,[(bar(3.91 if i<2 else 3.72),3)]))
z=zipfile.ZipFile(glob.glob('inputs/test-wagon-P1S.3mf')[0])
cfg=json.loads(z.read('Metadata/project_settings.config'))
cfg.update(prime_tower_width='46',layer_height='0.2',wipe_tower_x=['185'],wipe_tower_y=['70'],wall_loops='4',sparse_infill_density='25%',curr_bed_type='Textured PEI Plate')
out=zipfile.ZipFile('SideNames.3mf','w',8)
for f in ['[Content_Types].xml','_rels/.rels']:out.writestr(f,z.read(f))
out.writestr('Metadata/project_settings.config',json.dumps(cfg))
head='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021"><metadata name="Application">BambuStudio-02.09.02.65</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>'
build=conf=inst=''
def meta(k,v):return f'<metadata key="{k}" value="{v}"/>'
for i,(name,x,y,meshes) in enumerate(parts,1):
 comp=''
 conf+=f'<object id="{i}">'+meta('name',name)+meta('extruder',meshes[0][1])
 for j,(m,color) in enumerate(meshes):
  assert m.is_volume,(name,m.is_watertight)
  k=100+i*2+j
  head+=f'<object id="{k}" type="model"><mesh><vertices>'+''.join('<vertex x="%.7f" y="%.7f" z="%.7f"/>'%tuple(v) for v in m.vertices)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(v) for v in m.faces)+'</triangles></mesh></object>'
  comp+=f'<component objectid="{k}"/>'
  conf+=f'<part id="{k}" subtype="normal_part">'+meta('name',name+(' lettering' if j else ''))+meta('extruder',color)+'</part>'
 head+=f'<object id="{i}" type="model"><components>{comp}</components></object>'
 build+=f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0" printable="1"/>'
 conf+='</object>'
 inst+='<model_instance>'+meta('object_id',i)+meta('instance_id',0)+meta('identify_id',i+30)+'</model_instance>'
out.writestr('3D/3dmodel.model',head+'</resources><build>'+build+'</build></model>')
out.writestr('Metadata/model_settings.config','<config>'+conf+'<plate>'+meta('plater_id',1)+meta('plater_name','Will and Max')+meta('locked','false')+inst+'</plate></config>')
out.close()
