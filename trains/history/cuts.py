import trimesh as t,numpy as np
m=t.load('inputs/wml8.stl')
m.vertices[:,1]=21.8-m.vertices[:,1]
for ax,d in [(2,0),(2,4),(1,10),(1,12),(1,14),(1,16)]:
 s=m.section(np.eye(3)[ax],np.eye(3)[ax]*d)
 print(ax,d)
 for p in s.discrete:
  from shapely import LineString
  a=np.array(LineString(np.delete(p,ax,axis=1)).simplify(.06).coords)
  if min(a[:,0])<-63:print(a[a[:,0]<-57].round(2).tolist()[:30])
