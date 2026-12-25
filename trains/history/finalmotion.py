from finished import *
groups=w.split()
for i in (2,3,5,6):
 wheel=groups[i]
 center=wheel.bounds.mean(axis=0)
 frame=t.util.concatenate([test]+[g for j,g in enumerate(groups) if i!=j])
 for a in range(0,360,15):
  rot=wheel.copy().apply_transform(t.transformations.rotation_matrix(np.deg2rad(a),[0,0,1],center))
  g=t.boolean.intersection([rot,frame],check_volume=False)
  assert abs(g.volume)<1e-5,(i,a,g.volume)
 print(i,'ok')
