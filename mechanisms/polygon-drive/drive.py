"""Polygon transmission. Dimensions in mm. XY profiles extrude from zero."""
from math import cos,sin,pi,tan,acos,radians
from pathlib import Path
import numpy as np
import trimesh as tm
from shapely import Point, Polygon, box, union_all
from shapely.affinity import rotate,translate
R,H,N=85,174.3,16
STEP=360/N
GAP=31.65
LOW=H-R-2*GAP
BEARING=6.10
BORE=3.15
ARM=5.2
THICK=3.2
PARTS={}
def disk(r,x=0,y=0):
    return Point(x,y).buffer(r,quad_segs=24)
def register(name,profile,height):
    p=profile.simplify(.003,preserve_topology=True)
    assert p.is_valid and p.geom_type=='Polygon',name
    m=tm.creation.extrude_polygon(p,height,engine='earcut')
    assert m.is_volume and m.body_count==1,name
    PARTS[name]=(p,height,m)
    return p
def cog(n):
    pitch=.75*n
    pressure=radians(20)
    base=pitch*cos(pressure)
    root=pitch-1.875
    outer=pitch+1.5
    def half(r):
        a=acos(min(1,base/r))
        return (1.5*pi/2-.12)/(2*pitch)+tan(pressure)-pressure-tan(a)+a
    points=[]
    for i in range(n):
        def add(r,a):
            t=2*pi*i/n+a
            points.append((r*cos(t),r*sin(t)))
        add(root,-pi/n)
        add(root,-half(base)-.017)
        for r in np.linspace(base,outer,14):
            add(r,-half(r))
        add(outer,0)
        for r in np.linspace(outer,base,14):
            add(r,half(r))
        add(root,half(base)+.017)
    return Polygon(points)
def place(p,i):
    return translate(rotate(translate(p,yoff=-R),i*STEP,origin=(0,0)),yoff=H)
def station(i):
    return [place(box(x-1.75,-3.65,x+1.75,3.65),i) for x in (-ARM,ARM)]
def drive():
    for n in (16,26):
        p=cog(n)-disk(BORE/2)
        if n==26:
            for i in range(6):
                p-=rotate(disk(4,10.5),60*i,origin=(0,0))
        register('Gear'+str(n),p,6)
    # Bearing support coordinates are depth and vertical position.
    post=disk(5)|box(0,-5,54,5)|box(53,-3.5,62,3.5)
    register('Fork',post-disk(BEARING/2),THICK)
    hoop=disk(95,0,H)-disk(75,0,H)
    mast=box(-12,0,12,10)|box(-18,8,18,H-R)|Polygon([(-38,95),(-18,68),(18,68),(38,95),(0,88)])
    slots=[p for i in range(N) for p in station(i)]
    for h in (LOW,LOW+GAP):
        slots.extend(translate(p,yoff=h-H+R) for p in station(0))
    register('Chassis',(hoop|mast)-union_all(slots),8)
    foot=box(-68,-52,68,76).buffer(6)
    foot-=box(-12.2,53.8,12.2,62.2)
    foot-=box(63.8,-10.2,70.2,10.2)
    register('Base',foot,8)
    brace=box(-10,0,10,9)|Polygon([(-16,8),(16,8),(5,LOW+2),(-5,LOW+2)])|disk(5.5,0,LOW)
    register('Outboard',brace-disk(BEARING/2,0,LOW),6)
    register('Crank',disk(5.5).union(disk(5.5,18)).convex_hull-disk(BORE/2)-disk(1.7,18),8)
    register('Grip',disk(5)-disk(1.85),21)
    # Nest the test sockets at their actual working positions.
    test=union_all([box(-13,h-9,13,h+9) for h in (LOW,LOW+GAP,H-R)]+
                   [box(-9,LOW,9,H-R),place(box(-10,-9,10,9),1),
                    disk(6,0,H-R).union(place(disk(6),1)).convex_hull])
    test-=union_all(slots)
    register('Trial',test,8)
    jig=box(-5,-5,5,2*GAP+5)
    for y in (0,GAP,2*GAP):
        jig-=disk(1.57,0,y)
    register('Comb',jig,3.2)
    gauge=box(0,0,55,12)
    for j,d in enumerate((6,6.1,6.2,3.05,3.15,3.25)):
        gauge-=disk(d/2,(6,17,28,37,44,51)[j],6)
    register('Gauge',gauge,3.2)
def write_parts():
    path=Path('Parts')
    path.mkdir(exist_ok=True)
    for name,(_,_,m) in PARTS.items():
        out=path/(name+'.stl')
        m.export(out)
        test=tm.load_mesh(out)
        assert test.is_volume and test.body_count==1 and np.isclose(test.volume,m.volume,rtol=.0001),name
def plate(name,items):
    scene=tm.Scene()
    footprints=[]
    for j,(part,x,y,deg) in enumerate(items):
        p,h,m=PARTS[part]
        p=rotate(p,deg,origin=(0,0))
        dx,dy=x-p.bounds[0],y-p.bounds[1]
        p=translate(p,dx,dy)
        assert box(5,5,251,251).covers(p) and p.distance(box(0,0,18,28))>2,(part,p.bounds)
        for q in footprints:
            assert p.distance(q)>=2.49,(part,p.bounds,q.bounds,p.distance(q))
        footprints.append(p)
        obj=m.copy()
        obj.apply_transform(tm.transformations.rotation_matrix(radians(deg),[0,0,1]))
        obj.apply_translation([dx,dy,0])
        scene.add_geometry(obj,geom_name=f'{part}-{j}')
    out=Path('Plates')/(name+'.3mf')
    out.parent.mkdir(exist_ok=True)
    scene.export(out)
    check=tm.load_scene(out)
    assert len(check.geometry)==len(items)
    assert all(m.is_volume for m in check.geometry.values())
    print(name,len(items),check.bounds.round(2))
def check_drive():
    p,q=PARTS['Gear16'][0],PARTS['Gear26'][0]
    clearance=[]
    # Input at 90 degrees has a tooth pointing up. Idler has a valley down.
    for a in np.linspace(0,22.5,451):
        first=rotate(p,a,origin=(0,0))
        mid=translate(rotate(q,-a*16/26,origin=(0,0)),yoff=GAP)
        clearance.append(first.distance(mid))
    assert min(clearance)>.03,min(clearance)
    print('Minimum centered flank gap',min(clearance))
if __name__=='__main__':
    drive()
    check_drive()
    write_parts()
