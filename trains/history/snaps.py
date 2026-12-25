from pathlib import Path
import sys
src=Path('opposite.py').read_text()
exec(src[:src.index('parts=[]')])
def block(x,y,z,dx,dy,dz):
 return t.creation.box([dx,dy,dz]).apply_translation([x,y,z])
def slot(x):
 return t.boolean.union([block(x,-10,24.025,4.8,7,3.3),block(x,-7.661,24.025,7,2,4.2)])
def snap(m,x):
 # Open relief to back face. Root 2.65 above foot, undercut 0.25 mm each side.
 cut=block(x,.815,1.6,6.1,3.67,3.5)
 m=t.boolean.difference([m,cut])
 poly=s.Polygon([(1,2.96),(2.15,2.96),(2.15,-3.42),(2.65,-3.72),(2.65,-3.90),(1.88,-4.61),(1,-4.61)])
 arm=t.creation.extrude_polygon(poly,2.6,engine='earcut')
 other=arm.copy().apply_transform(t.transformations.rotation_matrix(np.pi,[0,1,0])).apply_translation([0,0,2.6])
 return t.boolean.union([m]+[a.apply_translation([x,0,0]) for a in [arm,other]])
def fit(m):
 return m.copy().apply_transform(t.transformations.rotation_matrix(np.pi,[1,0,0])).apply_translation([0,-11.814,25.325])
original=w.split()
deck=t.boolean.difference([deck,slot(-23),slot(23)])
assert deck.is_volume and len(deck.split())==1
original[1]=deck
w=t.util.concatenate(original)
parts=[]
for i,(name,col) in enumerate([('WILL',1),('MAX',2)]):
 exec(src[src.index(' p=s.Polygon()'):src.index(' # Actual print')].replace('\n ','\n').lstrip())
 for x in (-23,23):m=snap(m,x)
 assert len(m.split())==1 and m.is_volume
 test=fit(m)
 for obj in original:
  g=t.boolean.intersection([obj,test]);assert abs(g.volume)<.001
 for d in [.15,.65]:
  v=t.boolean.intersection([deck,test.copy().apply_translation([0,-d,0])]).volume
  print(name,d,v)
  assert (v>.001)==(d>.2)
 group=t.util.concatenate([w,m.copy().apply_translation([0,25,0])])
 parts.append((name+' snap car and load',177,28+160*i,[(group,col)]))
parts.insert(0,('V2 couplers',15,80,[(t.util.concatenate([k.copy().apply_translation([0,32*i,0]) for i in range(4)]),3)]))
outname='Snap-Trains'
if 'test' in sys.argv:
 outname='Snap-Test'
 sample=t.boolean.difference([block(0,-9.936,24.025,18,3.75,13),slot(0)])
 sample.apply_translation([0,9.936,-17.525])
 tab=snap(block(0,1.8,9.2,18,3.6,18.4),0)
 parts=[('Test slot',122,110,[(sample,1)]),('Test tab',122,130,[(tab,1)])]
tail=src[src.index('z=zipfile'):].replace('Opposite-Train',outname).replace("cfg.update(","cfg.update(print_sequence='by object' if outname=='Snap-Trains' else 'by layer',enable_prime_tower='0',").replace("layer_height='0.24'","layer_height='0.2'").replace("wall_loops='2'","wall_loops='3'").replace('10%','15%')
exec(tail)
