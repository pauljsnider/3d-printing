from newqa import *
def car(q):
 b=upright(t.util.concatenate(q[:-1]),13.310814,16.125)
 return [(rot(b,180),70.125),(b,70.125)]
mounts=[(F,71.389),(R,68.861)]+car(W)+car(M)
# place each socket with its backing plate at x=0 and outward along +x
mounted=[]
for b,x in mounts:
 base=move(b,-x,0,0)
 mounted.append(base)
 for component in [fork,stud]:
  def place(off,z=8.77):
   return move(rot(component,180),off,0,z)
  print('seat',round(intersect(base,place(3.04)).volume,5),'pull',round(intersect(base,place(3.7)).volume,3))
  assert intersect(base,place(3.04)).volume<1e-6
for ix,jx in [(1,2),(1,4),(3,4),(0,2),(0,4),(3,0),(5,0),(1,0)]:
 base=mounted[ix]
 D=3.04*2+8.25
 other=move(rot(mounted[jx],180),D,0,0)
 for a,b in [(fork,stud),(stud,fork)]:
  l=move(rot(a,180),3.04,0,8.77)
  r=move(b,D-3.04,0,8.77)
  for p,q in [(base,other),(l,other),(r,base)]:assert abs(intersect(p,q).volume)<1e-5,(ix,jx)
 print('joined',ix,jx,'head contact',intersect(l,r).volume)
heads=[intersect(fork,t.creation.box([10,8,8]).apply_translation([-5,y,2])) for y in [-4,4]]
for d in [8.25,8.6,9.5,10.5,11.5,12.5,14]:
 h=move(rot(stud,180),-d,0,0)
 req=[]
 for i,side in enumerate(heads):
  lo=0;hi=2
  for _ in range(10):
   mid=(lo+hi)/2
   if intersect(move(side,0,mid*(2*i-1),0),h).volume<1e-8:hi=mid
   else:lo=mid
  req.append(round(hi,3))
 print('spread',d,req)
