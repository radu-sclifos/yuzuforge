"""Freehand contours and pressure strokes with native cubic Bezier output."""
from math import dist, hypot

from vectors import Shape, _number, _positive


def _points(points, closed):
    pts = [tuple(map(_number, p)) for p in points]
    if closed and pts and pts[-1] == pts[0]:
        pts.pop()
    if len(pts) < (3 if closed else 2) or any(len(p) != 2 for p in pts):
        raise ValueError("expected distinct 2D knots")
    if any(a == b for a, b in zip(pts, pts[1:])):
        raise ValueError("remove consecutive duplicate knots")
    return pts


def _cubics(pts, smooth, closed=False, corners=()):
    """Centripetal Catmull-Rom tangents, scaled independently of point spacing."""
    if not 0 <= _number(smooth) <= 1:
        raise ValueError("smooth must be between zero and one")
    n = len(pts)
    if any(type(i) is not int or not 0 <= i < n for i in corners):
        raise ValueError("invalid corner index")
    pairs = list(zip(pts, pts[1:] + (pts[:1] if closed else [])))
    steps = [dist(p, q)**0.5 for p, q in pairs]
    _positive(*steps)
    slopes = [tuple((b-a)/h for a, b in zip(p, q)) for (p, q), h in zip(pairs, steps)]

    def control(i, j, sign):
        if i in corners or (not closed and i in (0, n-1)):
            tangent = slopes[j]
        else:
            a, b = steps[i-1], steps[i]
            tangent = [(b*u+a*v)/(a+b) for u, v in zip(slopes[i-1], slopes[i])]
        return tuple(x+sign*smooth*steps[j]*v/3 for x, v in zip(pts[i], tangent))

    return [(control(i, i, 1), control((i+1) % n, i, -1), end)
            for i, (_, end) in enumerate(pairs)]


def silhouette(points, *, smooth=1, corners=()):
    """Close a gesture through the supplied knots. Keep selected corners crisp."""
    pts = _points(points, True)
    curves = _cubics(pts, smooth, True, set(corners))
    return Shape((((pts[0],), *curves),))


def _cap(center, normal, direction, radius):
    """Two quarter circles from the positive normal to the negative normal."""
    def point(a, b):
        return tuple(x+radius*(a*u+b*v) for x, u, v in zip(center, normal, direction))
    k = 0.55228475
    return [(point(1, k), point(k, 1), point(0, 1)),
            (point(-k, 1), point(-1, k), point(-1, 0))]


def stroke(points, width, *, smooth=1, rounded=True):
    """Fit both sides through normal offsets. Width is full thickness at each knot."""
    pts = _points(points, False)
    widths = [width]*len(pts) if isinstance(width, (int, float)) else list(width)
    if len(widths) != len(pts):
        raise ValueError("provide one width per knot")
    _positive(*widths)
    dirs = []
    for (x, y), (u, v) in zip(pts, pts[1:]):
        length = hypot(u-x, v-y)
        dirs.append(((u-x)/length, (v-y)/length))
    top, bottom = [], []
    for i, ((x, y), w) in enumerate(zip(pts, widths)):
        a, b = dirs[max(i-1, 0)], dirs[min(i, len(dirs)-1)]
        dx, dy = a[0]+b[0], a[1]+b[1]
        size = hypot(dx, dy)
        if size < 0.5:
            raise ValueError("split sharp reversals into separate strokes")
        nx, ny = dy/size*w/2, -dx/size*w/2
        top.append((x+nx, y+ny))
        bottom.append((x-nx, y-ny))
    segments = [(top[0],), *_cubics(top, smooth)]
    u, v = dirs[-1]
    segments.extend(_cap(pts[-1], (v, -u), (u, v), widths[-1]/2)
                    if rounded else [(bottom[-1],)])
    segments.extend(_cubics(bottom[::-1], smooth))
    if rounded:
        u, v = dirs[0]
        segments.extend(_cap(pts[0], (-v, u), (-u, -v), widths[0]/2))
    return Shape((tuple(segments),))
