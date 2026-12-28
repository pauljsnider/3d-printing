import numpy as np,trimesh as t
m=t.load('Tails.stl')
m.apply_transform(t.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
m.apply_translation([128,51,-m.bounds[0,2]])
assert m.is_volume
m.export('flat.stl')
