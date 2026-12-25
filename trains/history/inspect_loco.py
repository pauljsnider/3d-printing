import xml.etree.ElementTree as E, glob,zipfile,numpy as np,trimesh as t
z=zipfile.ZipFile(glob.glob('inputs/*names trial.3mf')[0])
a=E.fromstring(z.read('3D/3dmodel.model'))
o=E.fromstring(z.read('3D/Objects/object_2.model'))
for c in a.findall('.//{*}component')[:10]:
 i=c.get('objectid')
 obj=o.find('.//{*}object[@id="'+i+'"]')
 v=np.array([[float(r.get(k)) for k in 'xyz'] for r in obj.findall('.//{*}vertex')])+np.fromstring(c.get('transform'),sep=' ')[9:]
 x,y,h=v.T
 m=t.Trimesh(np.array([(x+y)*.75/2**.5,(x-y)*.75/2**.5,h*.75]).T,[[int(r.get(k)) for k in ['v1','v2','v3']] for r in obj.findall('.//{*}triangle')])
 print(i,m.bounds.round(2))
 m.export('inputs/wml'+i+'.stl')
