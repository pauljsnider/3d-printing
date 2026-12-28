"""Build a single-piece PLA miniature from the original Blender GLB."""
import manifold3d as md
import numpy as np
import trimesh as tm
from scipy import ndimage as nd
from skimage.measure import marching_cubes

pitch = .015
origin = np.array([-125,-112,-24])
grid = np.zeros((250,220,470),bool)
def add(mesh):
    vox = mesh.voxelized(pitch)
    a,b,c = np.rint(vox.translation/pitch).astype(int)-origin
    i,j,k = vox.shape
    grid[a:a+i,b:b+j,c:c+k] |= nd.binary_fill_holes(vox.matrix)

for mesh in tm.load('KC Polar Bear.glb',process=False).dump():
    name = mesh.metadata['name']
    if name.startswith(('Tassel','Curved','Lip','Philtrum')):
        continue
    mesh.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    x,y,z = mesh.vertices.T
    if name == 'Form':
        # Sweep forepaws up and inward to sit against the chest.
        arm = np.clip((abs(x)-.39)/.26,0,1)*np.clip((z-2.8)/.4,0,1)*np.clip((5-z)/.7,0,1)
        reach = np.maximum(0,-y-.17)*arm
        z += .69*reach
        y += .4*reach
        x -= np.sign(x)*.26*reach
    if name.startswith('Pleated'):
        # Turn the floating ends into relief, burying the back in the chest.
        y[:] = np.where(y > np.median(y),y+.24,y)
    if name == 'Stone plinth':
        x *= .70
        y *= .70
        z *= .56
    add(mesh)

# Reinforce thin cloth and give projecting details a sloping underside.
X,Y,Z = [np.arange(n)+o for n,o in zip(grid.shape,origin)]
for z in range(grid.shape[2]-1,0,-1):
    if Z[z]*pitch < 1.12:
        break
    layer = grid[:,:,z]
    if not layer.any():
        continue
    # Move each occupied pixel diagonally or axially toward the torso.
    xx,yy = np.nonzero(layer)
    dx,dy = X[xx],Y[yy]+round(20*np.clip((Z[z]*pitch-5)/.8,0,1))
    if z%5:
        xx -= np.sign(dx)*(abs(dx)>=abs(dy))
        yy -= np.sign(dy)*(abs(dy)>abs(dx))
    grid[xx,yy,z-1] = True

field = nd.gaussian_filter(nd.binary_fill_holes(grid).astype('f'),1.12)
verts,faces,_,_ = marching_cubes(field,.5,allow_degenerate=False)
model = tm.Trimesh((verts+origin)*pitch,faces)
model = max(model.split(only_watertight=False),key=lambda m:abs(m.volume))
model.fix_normals()
model = model.simplify_quadric_decimation(face_count=90000)
print(model.is_volume, model.body_count,model.euler_number,flush=True)
solid=md.Manifold(md.Mesh(model.vertices.astype("f"),model.faces.astype("uint32"))).trim_by_plane((0,0,1),-.13)
print(solid.status())
data=solid.to_mesh()
model=tm.Trimesh(data.vert_properties,data.tri_verts,process=False)
model.apply_translation([0,0,-model.bounds[0,2]])
model.apply_scale(90/model.extents[2])
assert model.is_volume and model.body_count==1
print(model.extents,model.volume)
model.apply_translation([128,128,0])
model.export('Kansas City Polar Bear.stl')
