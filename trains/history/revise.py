from pathlib import Path
p=Path('build.py').read_text()
p=p.replace(' letters=s.Polygon()', ''' # Rear receiver wall and side skirts
 rear=box(56.2,0,5,1.6,14,9.6)-box(56.2,0,9,4,6.8,3.4)
 base=union(base,rear,*[box(0,y,5,52,2.4,9.4) for y in (-14.8,14.8)])
 letters=s.Polygon()''')
p=p[:p.index(' letters=s.affinity.scale')]+''' letters=s.affinity.scale(letters,36/(u-x),10/(v-y),origin=(0,0))
 ink=t.util.concatenate([ex(poly,.8) for poly in letters.geoms])
 ink.apply_transform(t.transformations.rotation_matrix(-np.pi/2,[1,0,0])).apply_translation([0,15.2,7.2])
 ink=t.util.concatenate([ink,ink.copy().apply_transform(t.transformations.rotation_matrix(np.pi,[0,0,1]))])
 return base-ink,ink
'''+p[p.index('wheel=cyl'):]
p=p.replace("Flatbeds.3mf","SideNames.3mf")
Path('side.py').write_text(p)
