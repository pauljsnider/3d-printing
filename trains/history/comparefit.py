import qa as old
from newqa import *
z1,z2=[zipfile.ZipFile(root/f) for f in ['Will-Max-Final.3mf','Will-Max-Final coupler fit.3mf']]
print('shared',set(z1.namelist())^set(z2.namelist()))
print('different',[f for f in z1.namelist() if z1.read(f)!=z2.read(f)])
for i,(a,b) in enumerate(zip(old.project.findall('.//{*}mesh'),project.findall('.//{*}mesh'))):
 print(i,len(a[0]),len(b[0]),len(a[1]),len(b[1]),mesh(b).is_volume)
print([i.attrib for i in project.findall('.//{*}item')])
for i,(a,b) in enumerate(zip(old.K+old.W+old.M,K+W+M)):
 print(i,len(a.vertices),len(b.vertices),round(a.volume-b.volume,5),np.array_equal(a.vertices,b.vertices),np.array_equal(a.faces,b.faces))
