import trimesh as t,numpy as np,zipfile,xml.etree.ElementTree as E
from pathlib import Path
from shapely import LineString
root=Path('inputs')
def xml(f):return E.fromstring(zipfile.ZipFile(root/f).read('3D/3dmodel.model'))
loc=xml('Will and Max names trial.3mf')
def mesh(o):
 return t.Trimesh([[float(v.get(k)) for k in 'xyz'] for v in o.findall('.//{*}vertex')],[[int(f.get(k)) for k in ['v1','v2','v3']] for f in o.findall('.//{*}triangle')])
project=xml('Will-Max-Final coupler fit.3mf')
K,W,M=[mesh(o).split() for o in project.findall('.//{*}mesh')]
def move(m,*p):return m.copy().apply_translation(p)
def rot(m,a):return m.copy().apply_transform(t.transformations.rotation_matrix(np.radians(a),[0,0,1]))
def upright(m,h,mid):
 a=m.copy()
 a.vertices=np.column_stack([a.vertices[:,0],a.vertices[:,2]-mid,h-a.vertices[:,1]])
 if a.volume<0:a.invert()
 return a
F,R=[upright(t.load('inputs/wml%d.stl'%j),21.7988,0) for j in (3,8)]
R=rot(R,180)
def lines(m,ax,v,eps=.035):
 s=m.section(np.eye(3)[ax],np.eye(3)[ax]*v)
 if s:
  for p in s.discrete:
   yield np.array(LineString(np.delete(p,ax,axis=1)).simplify(eps).coords)
if __name__=='__main__':
 print([a.get('transform') for a in loc.findall('.//{*}item')])
 print([a.bounds.round(2).flatten().tolist() for a in W])
 for b in [F,R]:
  for a in lines(b,1,.01):
   if max(a[:,0])>65: print(a[a[:,0]>64].round(2).tolist()[:35])
 for b in K[:2]:
  print(b.bounds.round(2))
  for a in lines(b,1,b.bounds.mean(axis=0)[1]+1.25):print(a.round(2).tolist()[:30])
def norm(b,u):
 return move(b,-u,-b.bounds.mean(axis=0)[1],0)
fork=norm(K[0],.2199)
stud=norm(K[1],-.9343)
def intersect(a,b):
 return t.boolean.intersection([a,b],check_volume=False)
