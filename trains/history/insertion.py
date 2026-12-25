from finished import *
# Compare deflected hook profiles to every slot wall, at 0.1 mm intervals.
from shapely.geometry import Polygon
for cx in [-23,23]:
 for side in [-1,1]:
  for lift in np.arange(0,5,.1):
   travel=np.interp(lift,[0,.29,.61,4,4.65],[0,0,.36,.36,0])
   deflected=[]
   for x,y in poly.exterior.coords:
    u=min(1,max(0,(5-y)/8.77))
    shift=travel*(1.5*u**2-.5*u**3)
    deflected.append([cx+side*(x-shift),-11.814-y-lift])
   p=Polygon(deflected)
   assert p.intersection(s.box(cx-3.5,-11.811,cx-2.4,-8.661)).area<1e-5,(lift,travel)
   assert p.intersection(s.box(cx+2.4,-11.811,cx+3.5,-8.661)).area<1e-5,(lift,travel)
print('Insertion envelope cleared')
