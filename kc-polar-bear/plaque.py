"""Add the raised two-layer zoo label to balanced.py's millimeter meshes."""
from pathlib import Path
import sys
import numpy as np
import trimesh as tm
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from manifold3d import CrossSection, Manifold as M, Mesh

class Outline(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.paths = []

    def _moveTo(self, p):
        self.paths.append([p])

    def _lineTo(self, p):
        self.paths[-1].append(p)

    def _qCurveToOne(self, control, end):
        a, b, c = map(np.array, (self.paths[-1][-1], control, end))
        for t in np.linspace(0, 1, 9)[1:]:
            self._lineTo((1-t)**2*a + 2*t*(1-t)*b + t*t*c)

def label(font):
    glyphs = font.getGlyphSet()
    x, paths = 0, []
    for char in 'Kansas City Zoo':
        glyph = glyphs[font.getBestCmap()[ord(char)]]
        pen = Outline(glyphs)
        glyph.draw(pen)
        paths.extend(np.asarray(p) + [x, 0] for p in pen.paths)
        x += glyph.width + 37
    points = np.vstack(paths)
    center = (points.max(0) + points.min(0))/2
    scale = 44 / np.ptp(points[:, 0])
    ink = CrossSection([(p[::-1]-center)*scale for p in paths])
    return ink.extrude(.4).translate((0, -22.75, 4.2))

def ledge():
    # Rounded front corners and a tapered connection to the stone.
    rings = []
    for z, r in [(0, 3.2), (3.4, 3.2), (4.2, 2.4)]:
        for sign in (-1, 1):
            for x,y in [(21,-24.5),(21,-20),(13,-12)]:
                rings.extend((sign*x+r*np.cos(a), y+r*np.sin(a), z)
                             for a in np.linspace(0, 2*np.pi, 48, endpoint=False))
    return M.hull_points(np.array(rings))

def update(name, extra):
    m = tm.load(name+'.stl')
    base = M(Mesh(m.vertices.astype('f'), m.faces.astype('uint32')))
    data = (base+extra).to_mesh()
    result = tm.Trimesh(data.vert_properties, data.tri_verts)
    assert result.is_volume
    print(name, result.bounds, result.body_count)
    result.export(Path('labeled') / (name+'.stl'))

if __name__ == '__main__':
    Path('labeled').mkdir(exist_ok=True)
    font = TTFont(sys.argv[1] if len(sys.argv)>1 else '/System/Library/Fonts/Supplemental/Arial Bold.ttf')
    letters = label(font)
    print(letters.bounding_box(),len(letters.decompose()))
    assert len(letters.decompose()) == 14
    update('Snow', ledge())
    update('Onyx', letters)
    for name in ('Scarlet','Tails'):
        p = Path(name+'.stl')
        (Path('labeled')/p).write_bytes(p.read_bytes())
