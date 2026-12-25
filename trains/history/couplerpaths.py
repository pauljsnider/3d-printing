import zipfile,re,collections
from shapely.geometry import LineString,box
import shapely as s
import numpy as np
data=zipfile.ZipFile('fit-verified.3mf').read('Metadata/plate_1.gcode').decode().splitlines()
segs=collections.defaultdict(list)
x=y=z=obj=0
width=.42
for line in data:
 if line.startswith('; Z_HEIGHT:'):z=float(line.split()[-1])
 if line.startswith('; LINE_WIDTH:'):width=float(line.split()[-1])
 if line.startswith('; start printing object, unique label id:'):obj=int(line.split()[-1])
 if line.startswith('; stop printing object'):obj=0
 if obj!=31:continue
 if not line.startswith('G1 '):continue
 v={a:float(b) for a,b in re.findall(r'([XYE])([-0-9.]+)',line)}
 X,Y=v.get('X',x),v.get('Y',y)
 if v.get('E',0)>0 and (X!=x or Y!=y):
  for j in range(4):
   for i in (0,1):
    cx=15+(.2199 if i==0 else -.9343)
    cy=78+32*j+(7.4474 if i==0 else -7.4474)
    if abs(y-cy)<6 and abs(Y-cy)<6 and min(x,X)<cx+.6:
     segs[j,i,z].append(([(x-cx,y-cy),(X-cx,Y-cy)],width))
 x,y=X,Y
from shapely import affinity
for j in range(4):
 r=[]
 for z in sorted({k[2] for k in segs}):
  def material(i):
   arr=segs[j,i,z]
   return s.union_all(s.buffer(s.linestrings([a[0] for a in arr]),[a[1]/2 for a in arr]))
  f=material(0)
  p=affinity.translate(affinity.scale(material(1),-1,-1,origin=(0,0)),xoff=-8.25)
  r.append([z,f.distance(p),f.intersection(p).area,f.intersection(affinity.translate(p,xoff=-3.25)).area])
 r=np.array(r)
 print(j,len(r),'min gap',round(r[:,1].min(),3),'overlap mm2 max',round(r[:,2].max(),4),'pull interference max',round(r[:,3].max(),3))
 if j==0:print(r[r[:,2]>0].round(4)[:6])
