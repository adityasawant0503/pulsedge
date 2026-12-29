"""The PulsEdge mark: five arms of a crystal on a true isometric grid, one standing taller than the rest.
Merged into three clean shapes: t (tops), l (faces lower left), r (faces lower right); 'all' is the outline."""
import math
from shapely.affinity import affine_transform
from shapely.geometry import Polygon
from shapely.ops import unary_union

BLUE = "#2b10ff"
ON_BLUE = ("#ffffff", "#b9b0ff", "#8073ff")
ON_WHITE = ("#8d80ff", "#2b10ff", "#12008c")
ON_BLACK = ("#ffffff", "#9d90ff", "#4a33ff")
C = math.sqrt(3) / 2


def _pj(x, y, z):
    return ((y - x) * C, (x + y) / 2 - z)


def _faces(c):
    x, y, z = c
    return {"t": [_pj(x, y, z + 1), _pj(x + 1, y, z + 1), _pj(x + 1, y + 1, z + 1), _pj(x, y + 1, z + 1)],
            "l": [_pj(x + 1, y, z), _pj(x + 1, y + 1, z), _pj(x + 1, y + 1, z + 1), _pj(x + 1, y, z + 1)],
            "r": [_pj(x, y + 1, z), _pj(x + 1, y + 1, z), _pj(x + 1, y + 1, z + 1), _pj(x, y + 1, z + 1)]}


def _path(g):
    d = ""
    for p in ([g] if g.geom_type == "Polygon" else getattr(g, "geoms", [])):
        if p.geom_type != "Polygon" or p.area < 1e-2:
            continue
        for ring in [p.exterior, *p.interiors]:
            q = list(ring.simplify(5e-3).coords)[:-1]
            d += "M" + "L".join(f"{a:.2f} {b:.2f}" for a, b in q) + "Z"
    return d


def _arm(axis, sign, n):
    return [tuple(sign * i if k == axis else 0 for k in range(3)) for i in range(1, n + 1)]


def build(size=100):
    cubes = [(0, 0, 0)] + _arm(2, 1, 3) + _arm(1, -1, 2) + _arm(1, 1, 2) + _arm(0, 1, 3) + _arm(2, -1, 3)
    out = {k: Polygon() for k in "tlr"}
    for c in sorted(cubes, key=sum):  # back to front: a nearer cube hides what is behind it
        f = {k: Polygon(v) for k, v in _faces(c).items()}
        near = unary_union([p.buffer(1e-6) for p in f.values()])
        out = {k: unary_union([out[k].difference(near), f[k]]) for k in out}
    whole = unary_union([p.buffer(1e-3, join_style=2) for p in out.values()])
    x0, y0, x1, y1 = whole.bounds
    s = size / (y1 - y0)
    m = [s, 0, 0, s, -x0 * s, -y0 * s]
    fix = lambda p: affine_transform(p.buffer(1e-3, join_style=2).buffer(-1e-3, join_style=2), m)
    d = {k: _path(fix(v)) for k, v in out.items()}
    d["all"] = _path(affine_transform(whole, m))
    d["cut"] = "".join(_path(fix(p).buffer(-.9, join_style=2)) for p in out.values())
    d["w"], d["h"] = round((x1 - x0) * s, 2), size
    return d


def shapes(m, colours):
    """One colour: the same faces with thin cuts between them. Three colours: the crystal."""
    if isinstance(colours, str):
        return f'<path d="{m["cut"]}" fill="{colours}"/>'
    under = f'<path d="{m["all"]}" fill="{colours[1]}"/>'  # hides hairline gaps between the faces
    return under + "".join(f'<path d="{m[k]}" fill="{c}"/>' for k, c in zip("tlr", colours))
