from pathlib import Path
a=Path('snaps.py').read_text().replace('24.025,4.8,7,3.3','24.1,4.8,7,3.5')
a=a[:a.index(' # Open')] + ''' # Each spring extends up into the base. Radius at the root blends into the crossbar.
 cut=block(x,2.25,1.65,6.8,6.5,3.7)
 m=t.boolean.difference([m,cut])
 arc=[(.40+.5*np.cos(u),5+.5*np.sin(u)) for u in np.linspace(0,np.pi/2,10)]
 outer=[(2.62+.5*np.cos(u),5+.5*np.sin(u)) for u in np.linspace(np.pi/2,np.pi,10)]
 poly=s.Polygon(arc+[(.40,5.85),(3.12,5.85)]+outer+[(2.12,-3.48),(2.70,-3.77),(2.70,-3.93),(1.85,-4.65),(.90,-4.65)])
''' + a[a.index(' arm=t.creation'):]
a=a.replace('for x in (-23,23):m=snap(m,x)','''m.apply_translation([0,3.5,0])
 m=t.boolean.union([m,block(0,1.85,9.2,124,3.7,18.4)])
 for x in (-23,23):m=snap(m,x)''').replace("outname='Snap-Trains'","outname='Will-Max-Final'").replace("outname=='Snap-Trains'","outname=='Will-Max-Final'").replace("cfg.update(print_sequence","cfg.update(enable_arc_fitting='0',initial_layer_speed='35',print_sequence")
a=a[:a.index("if 'test'")] +a[a.index('tail=src'):]
Path('finished.py').write_text(a)
