"""Perforated 200 mm refill reel. Units in millimeters."""
import numpy as np
import trimesh
from manifold3d import CrossSection as CS, Manifold, Mesh

T = 2.8
PITCH = 6
N = 180

def ring(outer, inner):
    return CS.circle(outer, 300) - CS.circle(inner, 300)

def flange(bore):
    # Staggered round holes leave continuous bands around the hub and rim.
    pitch, radius = 8.6, 3.3
    holes = []
    for j in range(-13,14):
        for i in range(-11,12):
            x = (i + .5*(j%2))*pitch
            y = j*pitch*np.sqrt(3)/2
            if 46 <= np.hypot(x,y) <= 91:
                holes.append(CS.circle(radius,24).translate((x,y)))
    assert pitch-2*radius >= 1.99
    print(len(holes), 'perforations')
    face = ring(100, bore) - CS([hole.to_polygons()[0] for hole in holes])
    for i in range(4):
        for a in (5,10):
            face -= CS.circle(1.25, 32).translate((97.4,0)).rotate(i*90+a)
    return face.extrude(T)

def profile(z, angle):
    # Right hand, flat crests, self-supporting flanks.
    d = abs((z-PITCH*angle/(2*np.pi)+3)%6-3)
    return np.clip(2.15-d,0,1.6)

def sleeve(socket):
    angle = np.arange(N)*2*np.pi/N
    height = 33 if socket else 47
    rows = []
    def row(r,z):
        rows.append(np.column_stack((r*np.cos(angle),r*np.sin(angle),np.full(N,z))))
    levels = np.linspace(0,height,height*5+1)
    for z in levels:
        if socket:
            r=40.4-max(0,z-32.4)*0.6
        else:
            r=40.4 if z<=24 else 35.5+np.minimum(profile(z,angle),min(1.6,47-z))
        row(r,z)
    for z in levels[::-1]:
        if socket:
            r=36.05+np.maximum(profile(z,angle),max(0,z-31.4))
        else:
            r=32.7+np.clip(23-z,0,4.9)
        row(r,z)
    v = np.vstack(rows)
    a = np.arange(len(v))
    b = np.where(a%N==N-1,a-N+1,a+1)
    c,d = (a+N)%len(v),(b+N)%len(v)
    f = np.vstack((np.column_stack((a,b,c)),np.column_stack((c,b,d))))
    return Manifold(Mesh(v.astype('f'),f.astype('uint32')))

def build(socket):
    # Exterior shoulder centers the cardboard tube on both sides.
    body = sleeve(socket) + flange(38.5)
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
        assert 50 <= width+2*T <= 68
        assert 47+33-(width+2*T) >= 12
        # A half-pitch offset must interfere, confirming the teeth engage.
        assert (hub ^ assembled.rotate((0,0,180))).volume() > 100
        print('Clear at',width)
