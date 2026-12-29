"""Run in a scratch directory beside balanced.py, plaque.py and the original GLB."""
import balanced as bear
from plaque import ledge, label, TTFont
import trimesh as tm
import numpy as np
def mm(s):
    return s.translate((0,0,-bear.low)).scale((bear.scale,)*3)

font=TTFont('/System/Library/Fonts/Supplemental/Arial Bold.ttf')
ink=label(font)
# Trim the chest pad at the collar seam. Use the original flat collar faces.
white=mm(bear.body)
base, head=sorted(white.decompose(),key=lambda m:m.bounding_box()[2])
base=base.trim_by_plane((0,0,-1),-95.6)+ledge()
face=mm(bear.black)
head+=face
base+=ink
collar=mm(bear.band)
tails=mm(bear.tails)
for name,solid in [('Body',base),('Head',head),('Collar',collar),('Ends',tails),
                   ('Details',face+ink)]:
    if name!='Details':
        assert len(solid.decompose())==1
    bear.save(name,solid)
for name,parts in [('White',['Body','Head']),('Blue',['Collar','Ends'])]:
    plate=[]
    for part,x in zip(parts,[108,154]):
        m=tm.load(part+'.stl')
        if part=='Ends':
            m.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
        m.apply_translation([x-m.bounds[:,0].mean(),128-m.bounds[:,1].mean(),-m.bounds[0,2]])
        plate.append(m)
    assert plate[0].bounds[1,0]+5<plate[1].bounds[0,0]
    result=tm.util.concatenate(plate)
    assert result.is_volume
    result.export(name+'.stl')
# Separate color regions for the assembled preview and paint guide.
bear.save('Fur',(base-ink)+(head-face))
