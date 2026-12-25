exec(open("fitjoin.py").read().split('for ix,jx in')[0])
def about(m,x,a):
 return move(rot(move(m,-x,0,0),a),x,0,0)
for d in [7.95,8.10,8.25,8.4,8.55]:
 s=move(rot(stud,180),-d,0,0)
 print('d',d)
 for direction in [-1,1]:
  for i in range(46):
   g=intersect(fork,about(s,3.003-d,i*direction))
   if g.volume>1e-6:break
  print('first contact',direction*i,round(g.volume,5))
for i,j in [(1,2),(0,2),(3,4)]:
 for a,b in [(fork,stud),(stud,fork)]:
  A=t.util.concatenate([mounted[i],move(rot(a,180),3.04,0,8.77)])
  B=t.util.concatenate([move(rot(mounted[j],180),14.33,0,0),move(b,11.29,0,8.77)])
  for direction in [-1,1]:
   for u in range(16):
    if intersect(A,about(B,8.287 if a is fork else 6.043,direction*u)).volume>1e-6:break
   print(i,j,'fork first',a is fork,'clear through',direction*(u-1))
