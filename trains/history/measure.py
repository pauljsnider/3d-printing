from pathlib import Path
import numpy as np,trimesh as t
w,c,k=[t.load(Path('inputs')/(f+'.stl')).apply_scale(.75) for f in ['Wagon-flatcar','Container','locomotive-couplers-v2']]
for m in [w,c,k]:
 print(m.bounds.round(2),m.is_volume)
 for b in m.split(only_watertight=False)[:12]:print(b.bounds.round(2).flatten(),b.volume.round(1))
w.apply_transform(t.transformations.rotation_matrix(np.pi/4,[0,0,1]))
w.apply_translation(-w.bounding_box.centroid)
for b in w.split():print(b.bounds.round(2).flatten())
