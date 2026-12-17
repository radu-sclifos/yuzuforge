"""Polygon clipping for filled vector shapes, using the nonzero winding rule."""
from fractions import Fraction
from math import atan2, lcm, tau

from vectors import Shape, draw

GRID = 10000  # Match the four decimal places in Shape.path().


def _delta(a, b):
    return b[0] - a[0], b[1] - a[1]


def _cross(a, b):
    return a[0]*b[1] - a[1]*b[0]


def _split(edges):
    """Split at exact intersections, including endpoints of collinear overlaps."""
    cuts = [{a, b} for a, b in edges]
    bounds = [(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]))
              for a, b in edges]
    order = sorted(range(len(edges)), key=lambda i: bounds[i][0])
    for index, i in enumerate(order):
        a, b = edges[i]
        u = _delta(a, b)
        left, right, top, bottom = bounds[i]
        for offset in range(index+1, len(order)):
            j = order[offset]
            x0, x1, y0, y1 = bounds[j]
            if x0 > right:
                break
            if y0 > bottom or y1 < top:
                continue
            c, d = edges[j]
            v, w = _delta(c, d), _delta(a, c)
            denom = _cross(u, v)
            if denom:
                t, s = Fraction(_cross(w, v), denom), Fraction(_cross(w, u), denom)
                if 0 <= t <= 1 and 0 <= s <= 1:
                    p = (a[0] + t*u[0], a[1] + t*u[1])
                    cuts[i].add(p)
                    cuts[j].add(p)
            elif not _cross(u, w):
                cuts[i].update(p for p in (c, d) if left <= p[0] <= right and top <= p[1] <= bottom)
                cuts[j].update(p for p in (a, b) if x0 <= p[0] <= x1 and y0 <= p[1] <= y1)
    pieces = set()
    for points in cuts:
        line = sorted(points)
        pieces.update(zip(line, line[1:]))
    return pieces


def _sides(edges, a, b):
    """Evaluate winding at the midpoint plus/minus an infinitesimal left normal."""
    den = 2*lcm(*(v.denominator for v in (*a, *b)))
    x, y = (int((p+q)*(den//2)) for p, q in zip(a, b))
    dx, dy = (int((q-p)*den) for p, q in zip(a, b))
    left = right = 0
    for (x0, y0), (x1, y1) in edges:
        if y < min(y0, y1)*den or y > max(y0, y1)*den or y0 == y1:
            continue
        u, v = x1-x0, y1-y0
        side = u*(y-y0*den) - v*(x-x0*den)
        # Lexicographic comparisons break ties without a scale-dependent epsilon.
        for sign in (1, -1):
            level = (y, sign*dx)
            above = (y0*den, 0) <= level
            below = (y1*den, 0) <= level
            if above == below:
                continue
            positive = (side, sign*(u*dx + v*dy)) > (0, 0)
            if positive == above:
                change = 1 if above else -1
                if sign == 1:
                    left += change
                else:
                    right += change
    return bool(left), bool(right)


def _loops(boundary):
    """Follow a filled face through shared vertices without joining touching islands."""
    outgoing = {}
    snapped = {}
    for a, b in boundary:
        outgoing.setdefault(a, []).append(b)
        for p in (a, b):
            key = tuple(round(v) for v in p)
            if snapped.setdefault(key, p) != p:
                raise ValueError("distinct vertices collapse at export precision")
    contours = []
    # Visit each candidate once, even on traces with many tiny isolated rings.
    for start, current in sorted(boundary):
        if (start, current) not in boundary:
            continue
        previous = start
        points = [start]
        while True:
            boundary.remove((previous, current))
            if current == start:
                break
            points.append(current)
            options = [p for p in outgoing.get(current, ()) if (current, p) in boundary]
            if not options:
                raise ValueError("open clipping boundary")
            back = _delta(current, previous)
            def turn(p):
                ray = _delta(current, p)
                return atan2(_cross(ray, back), ray[0]*back[0]+ray[1]*back[1]) % tau
            previous, current = current, min(options, key=turn)
        ring = [tuple(round(v) for v in p) for p in points]
        area = sum(_cross(a, b) for a, b in zip(ring, ring[1:] + ring[:1]))
        if not area:
            raise ValueError("contour collapsed at export precision")
        contours.extend(draw(*[(x/GRID, y/GRID) for x, y in ring]).contours)
    return Shape(tuple(contours))


def clip(first, second, operation):
    """Inputs are lists of polygon rings. Round once before exact segment arithmetic."""
    edges = []
    for rings in (first, second):
        group = []
        for ring in rings:
            points = [(round(x*GRID), round(y*GRID)) for x, y in ring]
            if len(set(points)) < 3:
                raise ValueError("degenerate contour, reduce tolerance or increase scale")
            group.extend((a, b) for a, b in zip(points, points[1:] + points[:1]) if a != b)
        edges.append(group)
    boundary = set()
    for a, b in _split(edges[0] + edges[1]):
        al, ar = _sides(edges[0], a, b)
        bl, br = _sides(edges[1], a, b)
        left, right = operation(al, bl), operation(ar, br)
        if left != right:
            boundary.add((a, b) if left else (b, a))
    return _loops(boundary)
