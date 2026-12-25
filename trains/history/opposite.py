from pathlib import Path
import numpy as np,trimesh as t,shapely as s,zipfile,json,glob
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
def get(f):
 a=t.load(Path('inputs')/(f+'.stl')).apply_scale(.75)
 a.apply_translation(-a.bounds.mean(axis=0))
 return a.apply_translation([0,0,-a.bounds[0,2]])
w=get('Wagon-flatcar').apply_transform(t.transformations.rotation_matrix(np.pi/4,[0,0,1]))
w.apply_translation([-w.bounds.mean(axis=0)[0],-w.bounds.mean(axis=0)[1],0])
k=get('locomotive-couplers-v2')
deck=w.split()[1]
level=13.311-1.5
parts=[]
for i,(name,col) in enumerate([('WILL',1),('MAX',2)]):
 p=s.Polygon()
 for path in TextPath((0,0),name,size=20,prop=FontProperties(family='DejaVu Sans',weight='bold')).to_polygons():
  p=p.symmetric_difference(s.Polygon(path))
 x,y,u,v=p.bounds
 p=s.affinity.translate(p,-(x+u)/2,-y+2.8)
 p=s.affinity.scale(p,96/(u-x),27/(v-y),origin=(0,2.8))
 p=p.union(s.box(-62,0,62,3.6))
 assert p.geom_type=='Polygon'
 m=t.creation.extrude_polygon(p,18.4,engine='earcut')
 # Actual print lies on its back, lettering faces up
 test=m.copy().apply_transform(t.transformations.rotation_matrix(np.pi,[1,0,0])).apply_translation([0,-level-.005,25.325])
 for move in [0,.35,-.35]:
  placed=test.copy().apply_translation([move,0,move])
  assert t.boolean.intersection([deck,placed]).volume<.001
 assert t.boolean.intersection([deck,test.copy().apply_translation([0,.05,0])]).volume>1
 parts.extend([(name+' flatcar',102,56+80*i,[(w,col)]),(name+' upright load',102,77+80*i,[(m,col)])])
for i in range(4):parts.append(('V2 coupler pair '+str(i+1),53+i*32,217,[(k,3)]))
z=zipfile.ZipFile(glob.glob('inputs/*names trial.3mf')[0])
cfg=json.loads(z.read('Metadata/project_settings.config'))
cfg.update(brim_type='no_brim',detect_narrow_internal_solid_infill='0',sparse_infill_pattern='gyroid',prime_tower_width='49',layer_height='0.24',wipe_tower_x=['184'],wipe_tower_y=['42'],wall_loops='2',sparse_infill_density='10%',curr_bed_type='Textured PEI Plate')
out=zipfile.ZipFile('Opposite-Train.3mf','w',8)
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
