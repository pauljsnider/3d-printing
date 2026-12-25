from side import *
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
fig,ax=plt.subplots(figsize=(10,4.6),facecolor='#f7f5f0')
ax.set_aspect('equal');ax.axis('off');ax.set_xlim(-83,64);ax.set_ylim(-4,61)
for i,(name,x,y,meshes) in enumerate(parts[:2]):
 cy=34-i*34
 def show(m,color):
  tri=m.triangles[(m.face_normals[:,1]>.001)&(m.triangles_center[:,1]>=0)][:,:,[0,2]]
  tri[:,:,1]=cy+21-tri[:,:,1]
  ax.add_collection(PolyCollection(tri,facecolors=color,edgecolors=color,linewidths=.16))
 ax.plot([-80,60],[cy,cy],lw=1,color='#c9c4bf')
 show(bar(3.91).apply_transform(t.transformations.rotation_matrix(np.pi,[0,0,1])).apply_translation([-50,0,9.4]),'#34363c')
 base,ink=meshes[0][0],meshes[1][0]
 show(base,'#2765c5' if i else '#e24732')
 show(ink,'#14151b')
 for xx in [-36,36]:
  for r,c in [(7.2,'#1f2127'),(6,'#42454b'),(3.9,'#25272d'),(2.4,'#373940')]:
   ax.add_patch(plt.Circle((xx,cy+7.2),r,color=c,zorder=5))
 # second drawbar inserted in receiver, shoulder .3 mm outside
 link=bar(3.91).apply_transform(t.transformations.rotation_matrix(np.pi,[0,0,1])).apply_translation([78.1,0,9.4])
 print(name,'rear overlap mm3',t.boolean.intersection([base,link]).volume)
 print('ink area per side',ink.volume/1.6)
plt.savefig('SideView.png',dpi=170,bbox_inches='tight',pad_inches=.08)
