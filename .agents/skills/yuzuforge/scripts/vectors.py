"""Closed vector contours for Yuzu artwork. Coordinates are local, with y down."""
from math import cos, isfinite, pi, radians, sin
from typing import NamedTuple


def _number(value):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not isfinite(value):
        raise ValueError("expected a finite coordinate")
    return value


def _positive(*values):
    if any(_number(v) <= 0 for v in values):
        raise ValueError("dimensions must be positive")


def _fmt(value):
    return f"{round(_number(value), 4) or 0:.4f}".rstrip("0").rstrip(".")


class Shape(NamedTuple):
    """Immutable contours. Each segment holds control points followed by its endpoint."""
    contours: tuple

    def transform(self, *, dx=0, dy=0, scale=1, angle=0, pivot=(0, 0), mirror=False):
        """Reflect horizontally, scale and rotate clockwise around pivot, then translate."""
        _positive(scale)
        ox, oy = map(_number, pivot)
        _number(dx)
        _number(dy)
        a = radians(_number(angle))
        c, s = cos(a) * scale, sin(a) * scale

        def point(x, y):
            x = ox - x if mirror else x - ox
            y -= oy
            return (ox + x*c - y*s + dx, oy + x*s + y*c + dy)

        return Shape(tuple(tuple(tuple(point(*p) for p in segment) for segment in contour)
                           for contour in self.contours))

    def reverse(self):
        """Flip winding, including the control point order on cubic curves."""
        def flip(contour):
            yield (contour[-1][-1],)
            for i in range(len(contour) - 1, 0, -1):
                yield contour[i][:-1][::-1] + (contour[i-1][-1],)
        return Shape(tuple(tuple(flip(c)) for c in self.contours))

    def path(self):
        parts = []
        for contour in self.contours:
            for i, segment in enumerate(contour):
                command = "M" if i == 0 else " LQC"[len(segment)]
                parts.append(command + " ".join(_fmt(v) for p in segment for v in p))
            parts.append("Z")
        return "".join(parts)


def _segments(start, segments):
    if len(start) != 2 or not segments:
        raise ValueError("expected a start point and at least one segment")
    result = []
    for coords in (start, *segments):
        if len(coords) not in (2, 4, 6):
            raise ValueError("expected 2, 4 or 6 coordinates")
        values = tuple(map(_number, coords))
        result.append(tuple(zip(values[::2], values[1::2])))
    return tuple(result)


def draw(start, *segments):
    """Start at (x,y). Each tuple is a line (2 values), quadratic (4) or cubic (6)."""
    result = _segments(start, segments)
    if len(result) == 2 and len(result[1]) == 1:
        raise ValueError("a single line has no fill")
    return Shape((result,))


def combine(*shapes):
    """Keep contours in one ink. This is a compound path, not a boolean union."""
    if not shapes:
        raise ValueError("expected at least one shape")
    return Shape(tuple(c for shape in shapes for c in shape.contours))


def ellipse(x, y, rx, ry=None):
    ry = rx if ry is None else ry
    _positive(rx, ry)
    a, b = 0.55228475 * rx, 0.55228475 * ry
    return draw((x, y-ry), (x+a, y-ry, x+rx, y-b, x+rx, y),
                (x+rx, y+b, x+a, y+ry, x, y+ry),
                (x-a, y+ry, x-rx, y+b, x-rx, y),
                (x-rx, y-b, x-a, y-ry, x, y-ry))


def box(x, y, width, height, radius=0):
    _positive(width, height)
    if not 0 <= _number(radius) <= min(width, height) / 2:
        raise ValueError("corner radius must fit the box")
    r, u, v = radius, x + width, y + height
    if not r:
        return draw((x, y), (u, y), (u, v), (x, v))
    return draw((x+r, y), (u-r, y), (u, y, u, y+r), (u, v-r), (u, v, u-r, v),
                (x+r, v), (x, v, x, v-r), (x, y+r), (x, y, x+r, y))


def star(x, y, outer, inner, tips=5):
    _positive(outer, inner)
    if type(tips) is not int or tips < 3 or inner >= outer:
        raise ValueError("expected at least three tips and a smaller inner radius")
    return draw(*[(x + r*sin(i*pi/tips), y - r*cos(i*pi/tips))
                  for i, r in enumerate((outer, inner) * tips)])


def heart():
    return draw((50, 94), (42, 84, 3, 60, 3, 32), (3, 5, 35, 0, 50, 22),
                (65, 0, 97, 5, 97, 32), (97, 60, 58, 84, 50, 94))


def cloud():
    return draw((22, 83), (0, 83, 0, 49, 21, 46), (22, 13, 64, 6, 74, 39),
                (102, 33, 106, 83, 78, 83))
