from newqa import *
for q in [W,M]:
 name=move(q[-1],0,-25,0)
 sign=name.copy().apply_transform(t.transformations.rotation_matrix(np.pi,[1,0,0])).apply_translation([0,-11.814,25.325])
 deck=q[1]
 plate=t.util.concatenate(q[:-1])
 print('seated',intersect(plate,sign).volume)
 for x in [-23,23]:
  for b,y in [(deck,-10),(sign,-10),(sign,-8.0)]:
   points=[a for a in lines(b,1,y) if abs(a[:,0].mean()-x)<6 and a[:,1].min()>20]
   if points:
    a=np.concatenate(points)
    print('section', np.r_[a.min(0),a.max(0)].round(3))
  print('lift',intersect(intersect(deck,move(sign,0,-.65,0)),t.creation.box([8,15,8]).apply_translation([x,-10,24])).volume)
 print('deck height',max(b.bounds[1,1] for b in q[:-1]))
for i,b in enumerate(K):
 ref=K[i%2]
 print(i,np.max(abs(np.sort(b.vertices-b.bounds.mean(0),axis=0)-np.sort(ref.vertices-ref.bounds.mean(0),axis=0))) if len(b.vertices)==len(ref.vertices) else 'mismatch')
