"""Trail Four. Millimetres, nose toward negative X, Z up."""
import numpy as np
import trimesh as tm
from pathlib import Path
from math import pi, sin, cos

def box(x,y,z,a,b,c):
    return tm.creation.box([a,b,c]).apply_translation([x,y,z])
def rod(a,b,r):
    return tm.creation.cylinder(radius=r,segment=[a,b],sections=40)
def pin(x,y,z,h,r):
    return rod([x,y,z],[x,y,h],r)
def hull(*parts):
    return tm.convex.convex_hull(np.vstack([p.vertices for p in parts]))
def union(parts):
    return tm.boolean.union(parts)
def cut(part,tools):
    return tm.boolean.difference([part]+tools)
def turn(p,a,axis=(0,0,1),origin=(0,0,0)):
    return p.copy().apply_transform(tm.transformations.rotation_matrix(a,axis,origin))
def move(p,*xyz):
    return p.copy().apply_translation(xyz)
def side(p,s):
    return p.copy().apply_scale([1,s,1])
def profile(points,y,w):
    from shapely.geometry import Polygon
    p=tm.creation.extrude_polygon(Polygon(points),w)
    return move(turn(p,pi/2,(1,0,0)),0,y+w/2,0)

# Wide lower tub, sculpted bonnet, rear load tray and impact bars.
body=[box(0,0,14,145,58,6),box(0,0,18,91,58,6),
      hull(box(-77,0,26,6,43,16),box(-46,0,33,12,58,31),box(-65,0,31,8,57,21)),
      hull(box(-75,0,35,6,25,4),box(-46,0,48,10,34,5)),
      box(-80,0,27,5,29,15),box(-81,0,18,7,52,5),
      box(57,0,28,28,57,27),box(74,0,34,12,56,15),
      box(78,0,44,4,56,7),box(47,0,44,7,57,7),
      box(80,0,27,5,49,6),box(0,0,23,85,8,7)]
for i in range(-3,4):
    body.append(box(-83,i*3.7,27,2.6,1.7,12))
for x in [-66,66]:
    body.append(rod((x,-29,21),(x,29,21),8))
holes=[rod((x,-40,21),(x,40,21),1.85) for x in (-66,66)]
cage=[hull(box(10,0,82,85,54,3),box(10,0,82,91,46,3))]
for s in (-1,1):
    body.extend([box(62,s*26,44,32,5,7),box(80,s*18,40,3,13,5),
                 box(0,s*29,18,87,7,6),box(0,s*32,16,88,5,4),
                 rod((-83,s*23,18),(-77,s*15,31),2.1),
                 hull(box(-79,s*18,34,3,9,4),box(-70,s*25,39,5,5,4)),
                 box(-80,s*18,34,3,7,2.4)])
    for x in (-66,66):
        # Arches clear the full rotating tire envelope.
        body.append(profile([(x-17,41),(x-10,46),(x+10,46),(x+17,41),
                             (x+16,39),(x+9,43),(x-9,43),(x-16,39)],s*32,14))
    for x in (-40,0,42):
        y=s*25
        body.append(box(x,y,34,11,10,28))
        holes.extend([pin(x,y,39,52,3.22),pin(x,y,48,56,4.35)])
        top={-40:-23,0:2,42:39}[x]
        cage.extend([pin(x,y,40,50,3),pin(x,y,48,51,3.9),
                     rod((x,y,49),(top,s*23,82),2.7)])
    cage.append(rod((42,s*25,49),(18,s*23,81),2))
    for x in (-40,0):
        y=36*s
        for z in (20,44.5):
            body.extend([pin(x,y,z,z+5.5,4.5),box(x,s*31,z+2.75,8,11,5.5)])
        holes.extend([pin(x,y,14,56,1.78),pin(x,y,10,20,4.3)])
        body.append(box(x+31,s*31,27,5,5,14))
        # Bucket seats with bolsters, headrests and a recessed center.
        a=x+25
        body.extend([box(a-4,s*13,24,20,18,6),
                     rod((a+6,s*13,24),(a+11,s*13,53),4),
                     box(a+11,s*13,55,6,12,9)])
        for dy in (-6,6):
            body.append(hull(box(a+5,s*13+dy,26,7,6,7),
                             box(a+10,s*13+dy,48,6,6,6),
                             box(a+7,s*13,39,5,9,18)))
body.append(rod((-42,13,34),(-29,13,41),2.2))
body.append(move(turn(tm.creation.torus(major_radius=6,minor_radius=1.4),1.12,(0,1,0)), -29,13,41))
body.append(rod((-29,6.5,41),(-29,19.5,41),1.35))
body=cut(union(body),holes)
cage=union(cage)

# Same door fits either row. Both faces have a flat lower sill.
door=cut(union([pin(0,0,26,44,4.4),profile([(0,26),(31,26),(34,30),(34,49),
    (26,49),(16,44),(6,43),(0,43)],0,4),
    profile([(4,29),(27,29),(32,34),(32,39),(23,33),(9,33)],2,2),
    profile([(6,41),(18,42),(27,47),(31,47),(31,44),(19,39),(11,39)],2,1.6),
    box(27,3,41,7,2.5,2)]),[pin(0,0,20,51,1.75)])
# Build a wheel face up. The raised central boss is the washer surface.
tire=[pin(0,0,0,14,18.6),pin(0,0,0,16,5)]
tire[0]=cut(tire[0],[pin(0,0,-1,15,11.6)])
for i in range(24):
    for j in (0,1):
        tire.append(turn(turn(box(19,0,3.5+7*j,2.7,3.5,6.9),(-1)**j*.19,
                                  (1,0,0),(19,0,3.5+7*j)),(i+.45*j)*pi/12))
for i in range(8):
    tire.append(turn(hull(box(4,0,6,3,4,12),box(12,1,7,3,3,14)),i*pi/4))
    tire.append(turn(pin(13,0,13,15,1.1),i*pi/4))
tire.append(cut(pin(0,0,13,15,15),[pin(0,0,12,16,11.5)]))
wheel=cut(union(tire),[pin(0,0,-2,18,1.8),box(0,0,-2,50,50,4)])
parts={'Tub':body,'Canopy':cage,'Wheel':wheel,'Door A':door,'Door B':side(door,-1)}
for name,p in parts.items():
    print(name,p.is_volume,p.body_count,p.bounds.round(2),flush=True)
    assert p.is_volume and p.body_count==1
def swing(x,s,degrees):
    return move(side(turn(door,np.deg2rad(degrees)),s),x,s*36,0)
def rolling(x,s,p=wheel):
    return move(turn(p,-s*pi/2,(1,0,0)),x,s*30,21)
def clear(a,b,label):
    v=tm.boolean.intersection([a,b]).volume
    assert v<.0001,(label,v)
def verify():
    clear(body,cage,'roof')
    for x in (-66,66):
        clear(body,rod((x,-52,21),(x,52,21),1.5),'axle')
    for s in (1,-1):
        for x in (-40,0):
            for fastener in [pin(x,s*36,15,53,1.5),pin(x,s*36,16,20,3.25),pin(x,s*36,50,53,2.8)]:
                clear(body,fastener,'hinge hardware')
                clear(cage,fastener,'canopy hardware')
                clear(swing(x,s,0),fastener,'door hardware')
    for s in (1,-1):
        for x in (-66,66):
            sweep=rolling(x,s,pin(0,0,0,16,20.95))
            clear(body,sweep,'tread')
        for x in (-40,0):
            # mirrored symmetry, check against both wheels and cabin
            for angle in range(0,91,3):
                d=swing(x,s,angle)
                for obstacle in [body,cage,rolling(-66,s,pin(0,0,0,16,20.95)),rolling(66,s,pin(0,0,0,16,20.95)),swing(-40-x,s,0)]:
                    if np.all(d.bounds[1]>obstacle.bounds[0]) and np.all(d.bounds[0]<obstacle.bounds[1]):
                        clear(d,obstacle,(x,s,angle))
    print('Motion OK')
def bed(p,x,y):
    return move(p,x-p.bounds[0,0],y-p.bounds[0,1],-p.bounds[0,2])
def plates():
    # Two separate single-material layouts. All locations measured from the lower left.
    dark=[bed(body,37,36),bed(turn(cage,pi,(1,0,0)),37,131)]
    dark.extend(bed(wheel,x,y) for x,y in [(151,130),(199,130),(151,178),(199,178)])
    red=[bed(side(door,s),x,y) for x in (78,130) for s,y in [(1,111),(-1,134)]]
    for name,group in [('01 Chassis',dark),('02 Doors',red)]:
        out=tm.util.concatenate(group)
        out.export(name+'.stl')
        reload=tm.load(name+'.stl')
        print(name,reload.body_count,reload.is_volume)
        assert reload.is_volume and reload.body_count==len(group)
if __name__=='__main__':
    plates()
    verify()
