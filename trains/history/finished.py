from pathlib import Path
import sys
src=Path('opposite.py').read_text()
exec(src[:src.index('parts=[]')])
def block(x,y,z,dx,dy,dz):
 return t.creation.box([dx,dy,dz]).apply_translation([x,y,z])
def slot(x):
 return t.boolean.union([block(x,-10,24.1,4.8,7,3.5),block(x,-7.661,24.025,7,2,4.2)])
def snap(m,x):
 # Each spring extends up into the base. Radius at the root blends into the crossbar.
 cut=block(x,2.25,1.65,6.8,6.5,3.7)
 m=t.boolean.difference([m,cut])
 arc=[(.40+.5*np.cos(u),5+.5*np.sin(u)) for u in np.linspace(0,np.pi/2,10)]
 outer=[(2.62+.5*np.cos(u),5+.5*np.sin(u)) for u in np.linspace(np.pi/2,np.pi,10)]
 global poly; poly=s.Polygon(arc+[(.40,5.85),(3.12,5.85)]+outer+[(2.12,-3.48),(2.70,-3.77),(2.70,-3.93),(1.85,-4.65),(.90,-4.65)])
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
 m.apply_translation([0,3.5,0])
 m=t.boolean.union([m,block(0,1.85,9.2,124,3.7,18.4)])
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
outname='Will-Max-Final'
tail=src[src.index('z=zipfile'):].replace('Opposite-Train',outname).replace("cfg.update(","cfg.update(enable_arc_fitting='0',initial_layer_speed='35',print_sequence='by object' if outname=='Will-Max-Final' else 'by layer',enable_prime_tower='0',").replace("layer_height='0.24'","layer_height='0.2'").replace("wall_loops='2'","wall_loops='3'").replace('10%','15%')
exec(tail)
