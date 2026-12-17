"""Path placement, tapered strokes, symmetries, patterns and filled clipping."""
from bisect import bisect_right
from math import atan2, degrees, dist, hypot
from operator import and_, or_

from vectors import _number, _positive, _segments, combine, draw
from vector_clip import clip


def _count(n):
    if type(n) is not int or n < 1:
        raise ValueError("expected a positive integer count")
    return n


def _distance(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    if not dx and not dy:
        return dist(p, a)
    t = ((p[0]-a[0])*dx + (p[1]-a[1])*dy) / (dx*dx + dy*dy)
    t = min(1, max(0, t))
    return dist(p, (a[0]+t*dx, a[1]+t*dy))


def _flatten(contour, tolerance):
    """Subdivide Beziers until all controls are close to the finite chord."""
    _positive(tolerance)
    points = [contour[0][0]]

    def visit(curve, depth):
        if all(_distance(p, curve[0], curve[-1]) <= tolerance for p in curve[1:-1]):
            if points[-1] != curve[-1]:
                points.append(curve[-1])
            return
        if depth >= 16:
            raise ValueError("curve too large for requested tolerance")
        row = curve
        left, right = [row[0]], [row[-1]]
        while len(row) > 1:
            row = [((a[0]+b[0])/2, (a[1]+b[1])/2) for a, b in zip(row, row[1:])]
            left.append(row[0])
            right.append(row[-1])
        visit(left, depth+1)
        visit(right[::-1], depth+1)

    for segment in contour[1:]:
        visit([points[-1], *segment], 0)
    return points


def _rings(shape, tolerance):
    return [_flatten(c, tolerance) for c in shape.contours]


def union(a, b, tolerance=0.1):
    return clip(_rings(a, tolerance), _rings(b, tolerance), or_)


def intersection(a, b, tolerance=0.1):
    return clip(_rings(a, tolerance), _rings(b, tolerance), and_)


def difference(a, b, tolerance=0.1):
    return clip(_rings(a, tolerance), _rings(b, tolerance), lambda x, y: x and not y)


def route(start, *segments, tolerance=0.1):
    """Sample an open line or Bezier chain using the same tuples as draw()."""
    contour = _segments(start, segments)
    points = _flatten(contour, tolerance)
    if len(points) < 2:
        raise ValueError("route needs distinct points")
    return points


def _measure(points):
    lengths = [0]
    directions = []
    for (x, y), (u, v) in zip(points, points[1:]):
        length = hypot(u-x, v-y)
        _positive(length)
        directions.append(((u-x)/length, (v-y)/length))
        lengths.append(lengths[-1]+length)
    if not directions:
        raise ValueError("route needs at least two points")
    return lengths, directions


def along(shape, points, count, *, anchor=(0, 0), orient=True):
    """Place copies by distance, including endpoints. A single copy sits halfway."""
    lengths, directions = _measure(points)
    copies = []
    for i in range(_count(count)):
        d = lengths[-1] * (i/(count-1) if count > 1 else 0.5)
        j = min(len(directions)-1, bisect_right(lengths, d)-1)
        u, v = directions[j]
        x, y = points[j]
        copies.append(shape.transform(pivot=anchor, angle=degrees(atan2(v, u)) if orient else 0,
                                      dx=x+(d-lengths[j])*u-anchor[0],
                                      dy=y+(d-lengths[j])*v-anchor[1]))
    return combine(*copies)


def ribbon(points, width, end_width=None):
    """Expand a smooth open route to a filled, flat-ended strip. Width may be f(t)."""
    lengths, dirs = _measure(points)
    if callable(width):
        if end_width is not None:
            raise ValueError("use a width function or two widths")
        profile = width
    else:
        end = width if end_width is None else end_width
        _positive(width, end)
        def profile(t):
            return width + (end-width)*t
    left, right = [], []
    for i, (x, y) in enumerate(points):
        w = profile(lengths[i]/lengths[-1])
        _positive(w)
        a, b = dirs[max(0, i-1)], dirs[min(i, len(dirs)-1)]
        denom = 1 + a[0]*b[0] + a[1]*b[1]
        if denom < 0.25:
            raise ValueError("turn too sharp for a ribbon, round the corner first")
        k = w/(2*denom)
        dx, dy = -(a[1]+b[1])*k, (a[0]+b[0])*k
        left.append((x+dx, y+dy))
        right.append((x-dx, y-dy))
    return draw(*(right + left[::-1]))


def radial(shape, count, *, pivot=(50, 50), sweep=360, start=0, reflect=False):
    """Repeat an off-center motif over a sweep, optionally mirroring each sector."""
    step = _number(sweep)/_count(count)
    if reflect:
        shape = combine(shape, shape.transform(pivot=pivot, mirror=True).reverse())
    return combine(*(shape.transform(pivot=pivot, angle=start+i*step) for i in range(count)))


def tile(shape, columns, rows, dx, dy, *, stagger=0, alternate=False):
    """Repeat a motif or call a factory(column, row) for procedural variations."""
    _count(columns)
    _count(rows)
    copies = []
    for j in range(rows):
        for i in range(columns):
            motif = shape(i, j) if callable(shape) else shape
            if alternate and (i+j) % 2:
                motif = motif.transform(mirror=True).reverse()
            copies.append(motif.transform(dx=i*dx+(j%2)*stagger, dy=j*dy))
    return combine(*copies)
