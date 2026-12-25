from pathlib import Path
src=Path('side.py').read_text()
exec(src[:src.index('def deck')])
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
fig,ax=plt.subplots(figsize=(10,5),facecolor='#faf7f3')
ax.set_aspect('equal'); ax.axis('off');ax.set_xlim(-46,46);ax.set_ylim(-3,48)
parts=[]
for i,(name,col) in enumerate([('WILL',2),('MAX',1)]):
 p=s.Polygon()
 for path in TextPath((0,0),name,size=20,prop=FontProperties(family='DejaVu Sans',weight='bold')).to_polygons():
  p=p.symmetric_difference(s.Polygon(path))
 x,y,u,v=p.bounds
 p=s.affinity.translate(p,-(x+u)/2,-y+2.6)
 p=s.affinity.scale(p,66/(u-x),18/(v-y),origin=(0,2.6))
 p=p.union(s.box(-37,0,37,3.2))
 assert p.geom_type=='Polygon'
 m=ex(p,12)
 assert m.is_volume
 m.export(name+'-cargo.stl')
 parts.append((name,120,90+i*44,[(m,col)]))
 v=m.triangles.copy()
 v[:,:,0]+=(12-v[:,:,2])*0
 v[:,:,1]+=(12-v[:,:,2])*0+25*(1-i)
 for j,mask in enumerate([m.face_normals[:,0]>.001,m.face_normals[:,1]>.001,m.face_normals[:,2]>.99]):
  if j!=2:continue
  c=[['#982d25','#f77754','#df4029'],['#123a81','#6594ef','#285dc1']][i][j]
  ax.add_collection(PolyCollection(v[mask,:,:2],facecolors=c,edgecolors=c,linewidths=.25))
plt.savefig('NameCargo.png',dpi=150,bbox_inches='tight',pad_inches=.06)
exec(src[src.index('z=zipfile'):].replace('SideNames.3mf','Cargo.3mf'))
