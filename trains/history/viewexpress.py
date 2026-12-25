from opposite import *
from PIL import Image,ImageDraw,ImageFilter
W,H=2400,2020
im=Image.new('RGB',(W,H),'#f6f4ee')
for cy in [850,1820]:
 sh=Image.new('L',(W,H))
 ImageDraw.Draw(sh).ellipse((230,cy-80,2270,cy+100),fill=80)
 im.paste((41,29,21),(0,0,W,H),sh.filter(ImageFilter.GaussianBlur(52)))
pix=np.array(im).copy()
buf=np.full((H,W),-1e5)
R=t.transformations.rotation_matrix(-.24,[1,0,0])[:3,:3]@t.transformations.rotation_matrix(-.32,[0,1,0])[:3,:3]
for i,cy in enumerate([840,1810]):
 a=w.copy().apply_translation([0,-13.311,-16.125])
 b=parts[2*i+1][-1][0][0].copy().apply_transform(t.transformations.rotation_matrix(np.pi,[1,0,0])).apply_translation([0,-25.122,9.2])
 for obj in [a,b]:
  obj.vertices=obj.vertices@R.T*13.3+[1200,cy,0]
  color=np.array([[20,92,193],[220,50,35]][i])
  for face,n in zip(obj.triangles,obj.face_normals):
   if n[2]<1e-5:continue
   x0,y0=np.floor(face[:,:2].min(0)).astype(int).clip(0)
   x1,y1=np.ceil(face[:,:2].max(0)).astype(int)
   x1,y1=min(x1,W),min(y1,H)
   if x1<=x0 or y1<=y0:continue
   y,x=np.ogrid[y0:y1,x0:x1]
   u,v=face[1:]-face[0]
   D=u[0]*v[1]-u[1]*v[0]
   f=((x-face[0,0])*v[1]-(y-face[0,1])*v[0])/D
   g=((y-face[0,1])*u[0]-(x-face[0,0])*u[1])/D
   z=face[0,2]+u[2]*f+v[2]*g
   q=buf[y0:y1,x0:x1]
   good=(f>=-1e-6)&(g>=-1e-6)&(f+g<1.000001)&(z>q)
   q[good]=z[good]
   shade=.45+.62*max(0,n@[-.36,-.58,.73])
   pix[y0:y1,x0:x1][good]=(color*shade+12*max(0,-n[1])).clip(0,255)
Image.fromarray(pix).resize((1440,1212),Image.Resampling.LANCZOS).save('Opposite/Assembled.png')
