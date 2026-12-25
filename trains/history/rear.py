import trimesh as t,numpy as np
m=t.load('inputs/wml8.stl')
m.vertices[:,1]=21.8-m.vertices[:,1]
for ax,d in [(0,-68)]:
 s=m.section(np.eye(3)[ax],np.eye(3)[ax]*d)
 print(ax,d)
 for p in s.discrete:
  from shapely import LineString
  a=np.array(LineString(np.delete(p,ax,axis=1)).simplify(.06).coords)
  print(a.round(2).tolist()[:60])
