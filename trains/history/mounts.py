from measure import *
from shapely import LineString
for y in [-13,-11,-9,-8,-7]:
 print('cut',y)
 for p in w.split()[1].section([0,1,0],[0,y,0]).discrete:
  a=LineString(p[:,[0,2]]).simplify(.07)
  print(np.round(a.bounds,2),len(a.coords))
