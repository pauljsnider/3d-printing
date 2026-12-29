"""Lightweight 200 mm refill reel. Units in millimeters."""
import numpy as np
import trimesh
from manifold3d import CrossSection as CS, Manifold, Mesh

T = 2.4
PITCH = 6
N = 180

def ring(outer, inner):
    return CS.circle(outer, 300) - CS.circle(inner, 300)

def flange(bore):
    # Rounded spoke junctions, continuous roller track and four pairs of end holes.
    face = ring(100, 94.8) + ring(69, 66.4) + ring(46, bore)
    for i in range(16):
        face += CS.square((52, 5.2)).translate((44,-2.6)).rotate(i*22.5)
    face = face.offset(2.2, quality=32).offset(-2.2, quality=32)
    for i in range(4):
        for a in (5,10):
            face -= CS.circle(1.45, 32).translate((97.4,0)).rotate(i*90+a)
    return face.extrude(T)

def profile(z, angle):
    # Right hand, flat crests, self-supporting flanks.
    d = abs((z-PITCH*angle/(2*np.pi)+3)%6-3)
    return np.clip(2.15-d,0,1.6)

def sleeve(socket):
    angle = np.arange(N)*2*np.pi/N
    height = 33 if socket else 44
    rows = []
    def row(r,z):
        rows.append(np.column_stack((r*np.cos(angle),r*np.sin(angle),np.full(N,z))))
    levels = np.linspace(0,height,height*5+1)
    for z in levels:
        if socket:
            r=40.4-max(0,z-32.4)*0.6
        else:
            r=40.4 if z<=24 else 36.7+np.minimum(profile(z,angle),min(1.6,44-z))
        row(r,z)
    for z in levels[::-1]:
        if socket:
            r=37.25+np.maximum(profile(z,angle),max(0,z-31.4))
        else:
            r=35.1+np.clip(23-z,0,3.65)
        row(r,z)
    v = np.vstack(rows)
    a = np.arange(len(v))
    b = np.where(a%N==N-1,a-N+1,a+1)
    c,d = (a+N)%len(v),(b+N)%len(v)
    f = np.vstack((np.column_stack((a,b,c)),np.column_stack((c,b,d))))
    return Manifold(Mesh(v.astype('f'),f.astype('uint32')))

def build(socket):
    # Exterior shoulder centers the cardboard tube on both sides.
    body = sleeve(socket) + flange(39.45)
    assert body.status().name=='NoError'
    m = body.to_mesh()
    obj = trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts,process=False)
    assert obj.is_volume and obj.body_count==1 and obj.is_watertight
    assert np.allclose(obj.extents[:2],200,atol=.05)
    print(obj.extents,round(obj.volume*.00124,1),'g solid')
    obj.export(('02 Socket' if socket else '01 Hub')+'.stl')
    return body

if __name__=='__main__':
    hub, socket = build(False),build(True)
    for width in (59,60,61,62):
        assembled = socket.rotate((180,0,(width%6)*60)).translate((0,0,width+2*T))
        # phase is measured from the print bed, so include flange thickness
        assembled = assembled.rotate((0,0,2*T*60))
        assert (hub ^ assembled).volume()<1e-5
        assert width+2*T<=68
        print('Clear at',width)
