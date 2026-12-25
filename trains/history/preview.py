from build import *
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle
fig,ax=plt.subplots(figsize=(10,6),facecolor='#f2eee6')
ax.set_aspect('equal');ax.axis('off');ax.set_xlim(-82,68);ax.set_ylim(-48,48)
for i,(name,x,y,meshes) in enumerate(parts[:2]):
 cy=22-i*44
 for m,dx,dy,color in [(bar(3.91),-50,cy,'#242426')]+[(m,0,cy,['','#325bcd','#e54432','#18191b'][c]) for m,c in meshes]:
  v=m.vertices.copy()
  v[:,1]*=-1
  if dx:v[:,0]*=-1
  for f in m.faces[m.face_normals[:,2]<-.99]:
   a=v[f,:2]+[dx,dy]
   ax.fill(*a.T,color=color,linewidth=.35)
plt.savefig('Decks.png',dpi=160,bbox_inches='tight',pad_inches=.08)
