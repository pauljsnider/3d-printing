import zipfile,re,collections
from shapely.geometry import LineString,box
import shapely as s
import numpy as np
data=zipfile.ZipFile('Will-Max-Final-check.3mf').read('Metadata/plate_1.gcode').decode().splitlines()
segs=collections.defaultdict(list)
x=y=z=obj=0
width=.42
for line in data:
 if line.startswith('; Z_HEIGHT:'):z=float(line.split()[-1])
 if line.startswith('; LINE_WIDTH:'):width=float(line.split()[-1])
 if line.startswith('; start printing object, unique label id:'):obj=int(line.split()[-1])
 if line.startswith('; stop printing object'):obj=0
 if obj not in [32,33] or not (z<=3.6 or 22<=z<=26.2):continue
 if not line.startswith('G1 '):continue
 v={a:float(b) for a,b in re.findall(r'([XYE])([-0-9.]+)',line)}
 X,Y=v.get('X',x),v.get('Y',y)
 if v.get('E',0)>0 and (X!=x or Y!=y):
  for cx in (154,200):
   cy=(26 if obj==32 else 186)+(25 if z<4 else 0)
   if min(X,x)<cx+4 and max(X,x)>cx-4 and min(Y,y)<cy+6 and max(Y,y)>cy-13:
    segs[obj,cx,z].append(([(x-cx,y-cy),(X-cx,Y-cy)],width))
 x,y=X,Y
for obj in [32,33]:
 for cx in (154,200):
  checks=[]
  for z in np.round(np.arange(.2,2.61,.2),2).tolist()+np.round(np.arange(22.6,25.61,.2),2).tolist():
   arr=segs[obj,cx,z]
   lines=s.linestrings([i[0] for i in arr])
   material=s.union_all(s.buffer(lines,[a[1]/2 for a in arr]))
   if z<4:
    end=material.intersection(box(-4,-5,4,-3.5))
    mid=material.intersection(box(-4,-2,4,-1))
    checks.append([z,end.bounds[2]-end.bounds[0],mid.bounds[2]-mid.bounds[0],material.distance(LineString([(0,-3),(0,4)]))])
   else:
    gap=material.distance(LineString([(0,-11.8),(0,-8.95)]))*2
    checks.append([z,gap,0,0])
  a=np.array(checks)
  print(obj,cx,'hook,stem,halfGap min/max',a[:13,1:].min(0).round(2),a[:13,1:].max(0).round(2),'slot',a[13:,1].round(2))
