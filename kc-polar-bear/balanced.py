"""Make a 127 mm, three-material figure from the original KC sculpture."""
import numpy as np
import trimesh as tm
from manifold3d import Manifold as M, Mesh

def ball(p,r):
    return M.sphere(1,32).scale(r).translate(p)

def load():
    for m in tm.load('KC Polar Bear.glb', process=False).dump():
        name=m.metadata['name']
        if name not in ('Form','Stone plinth','Nose') and not name.startswith('Wrapped'):
            continue
        m.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
        m.merge_vertices(merge_tex=True,merge_norm=True)
        if name=='Form':
            x,y,z=m.vertices.T
            arm=np.clip((abs(x)-.38)/.3,0,1)*np.clip((z-2.8)/.4,0,1)*np.clip((5-z)/.7,0,1)
            reach=np.maximum(0,-y-.17)*arm
            z+=.46*reach
            y+=.19*reach
            x-=np.sign(x)*.15*reach
        a=M(Mesh(m.vertices.astype('f'),m.faces.astype('uint32')))
        assert a.volume()>0
        yield name,a.simplify(.0015)

def ribbon(short):
    # Flat rear surface for a face-up print and glue attachment.
    strips=[]
    for i in range(6):
        x=(.095 if short else .018)+.069*(i-2.5)
        y=-.931 if short else -.871
        top=ball((x,y,4.99),(.062,.157 if short else .096,.065))
        foot=ball((x+(.176 if short else -.19),y,3.86 if short else 2.716),(.061,.154 if short else .093,.075))
        strips.append(M.batch_hull([top,foot]))
        strips.append(ball((x+(.18 if short else -.194),y,3.806 if short else 2.66),(.029,.147 if short else .078,.12)))
    return sum(strips,M())

def save(name,s):
    data=s.simplify(.00045).to_mesh()
    m=tm.Trimesh(data.vert_properties,data.tri_verts,process=False)
    assert m.is_volume
    print(name,m.extents,m.volume,m.body_count,len(m.faces),flush=True)
    m.export(name+'.stl')

parts=dict(load())
body=parts['Form']+parts['Stone plinth'].scale((.74,.76,.67)).translate((0,0,.035))
# Restrict the wrap to a continuous run of red layers.
low=body.bounding_box()[2]
scale=127/(body.bounding_box()[5]-low)
bottom=low+95.6/scale
top=low+105.2/scale
band=M.cylinder(top-bottom,.59,.505,96).translate((0,-.111,bottom))
for i in range(3):
    r=.661-.031*i
    band+=M.batch_hull([ball(((r-.112)*np.cos(a),-.11+(r-.095)*np.sin(a),bottom+.101+.148*i+.019*np.cos(a)),(.112,.112,.111)) for a in np.linspace(0,2*np.pi,52,endpoint=False)])
band+=ball((.055,-.72,4.98),(.305,.206,.195))
zone=M.cube((4,4,top-bottom)).translate((-2,-2,bottom))
band=(band+body)^zone
body-=zone
# A shallow, flat bonding land inside the silhouette of the long tail.
land=M.batch_hull([ball((-.14,-.71,2.93),(.121,.138,.135)),
                   ball((.001,-.694,4.78),(.125,.168,.15))])
front=M.cube((1,1,2.84)).translate((-.49,-1.805,2.52))
body=(body+land)-front
band-=front
tails=(ribbon(False)+ribbon(True)+ball((.054,-.909,4.98),(.294,.215,.168)))^front
for step in np.arange(0,1.3,.025):
    assert ((body+band)^tails.translate((0,-step,0))).volume()<1e-6,step
red=band+tails
black=parts['Nose'].scale((1.12,1.018,1))
for sign in [-1,1]:
    black+=ball((sign*.248,-.675,6.226),(.069,.072,.066))
def stroke(points):
    ends=[ball(p,(.023,.034,.023)) for p in points]
    return sum((M.batch_hull([a,b]) for a,b in zip(ends,ends[1:])),M())
black+=stroke([(x,-1.035+2.56*x*x,5.938+.77*x*x) for x in np.linspace(-.214,.214,19)])
black+=stroke([(0,-1.035,5.938),(0,-1.05,6.09)])
whole=body+red+black
assert abs(whole.volume()-body.volume()-red.volume()-black.volume())<.1
for name,s in [('Snow',body-black),('Scarlet',band),('Onyx',black),('Ivory',whole),('Tails',tails)]:
    save(name,s.translate((0,0,-low)).scale((scale,)*3))
