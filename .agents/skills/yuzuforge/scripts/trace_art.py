"""Trace flat artwork as polygons, periodic curves or optional VTracer splines."""
from bisect import bisect_right
from math import exp
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET
import zlib

from illustration import vector
from organic import silhouette
from vector_clip import GRID, _loops
from vector_tools import _distance
from vectors import _positive, combine, draw


def _png(path):
    """Read bounded, non-interlaced 8-bit RGB/RGBA PNG input, ignoring color profiles."""
    with Path(path).open("rb") as stream:
        raw = stream.read(32*1024*1024+1)
    if len(raw) > 32*1024*1024 or not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("expected a PNG up to 32 MiB")
    pos = 8
    compressed = bytearray()
    header = None
    while pos+12 <= len(raw):
        length, tag = struct.unpack_from(">I4s", raw, pos)
        end = pos+8+length
        if end+4 > len(raw) or zlib.crc32(raw[pos+4:end]) != struct.unpack_from(">I", raw, end)[0]:
            raise ValueError("invalid PNG chunk")
        data = raw[pos+8:end]
        if tag == b"IHDR" and pos == 8 and length == 13:
            w, h, depth, mode, compression, filtering, interlace = struct.unpack(">IIBBBBB", data)
            if (not w or not h or w*h > 4194304 or max(w, h) > 8192 or depth != 8
                    or mode not in (2, 6) or compression or filtering or interlace):
                raise ValueError("use non-interlaced 8-bit RGB/RGBA PNG up to 4 MP")
            header = w, h, 3 if mode == 2 else 4
        elif header is None or tag in (b"tRNS", b"acTL", b"IHDR"):
            raise ValueError("use a single RGB or RGBA PNG with explicit alpha")
        elif tag == b"IDAT":
            compressed.extend(data)
        elif tag == b"IEND":
            break
        pos = end+4
    else:
        raise ValueError("incomplete PNG")
    w, h, channels = header
    stride = w*channels
    size = h*(stride+1)
    decoder = zlib.decompressobj()
    try:
        pixels = decoder.decompress(compressed, size+1)
    except zlib.error as exc:
        raise ValueError("invalid PNG compression") from exc
    if len(pixels) != size or not decoder.eof:
        raise ValueError("invalid PNG pixel count")

    def rows():
        prev = bytearray(stride)
        for offset in range(0, size, stride+1):
            mode = pixels[offset]
            if mode > 4:
                raise ValueError("invalid PNG filter")
            row = bytearray(pixels[offset+1:offset+1+stride])
            if mode:
                for i, sample in enumerate(row):
                    a = row[i-channels] if i >= channels else 0
                    b = prev[i]
                    if mode == 4:
                        c = prev[i-channels] if i >= channels else 0
                        p = a+b-c
                        da, db, dc = abs(p-a), abs(p-b), abs(p-c)
                        prediction = a if da <= min(db, dc) else b if db <= dc else c
                    else:
                        prediction = a if mode == 1 else b if mode == 2 else (a+b)//2
                    row[i] = (sample+prediction) % 256
            yield row
            prev = row
    return w, h, channels, rows()


def _simplify(points, tolerance):
    """Split a ring at a distant vertex before simplifying its two open halves."""
    pivot = max(range(len(points)), key=lambda i: sum((a-b)**2 for a, b in zip(points[i], points[0])))
    pts = points + points[:1]
    keep = {0, pivot}
    stack = [(0, pivot), (pivot, len(points))]
    while stack:
        lo, hi = stack.pop()
        if hi-lo <= 1:
            continue
        error, index = max((_distance(pts[i], pts[lo], pts[hi]), i) for i in range(lo+1, hi))
        if error > tolerance:
            keep.add(index)
            stack.extend(((lo, index), (index, hi)))
    return [pts[i] for i in sorted(keep)] if len(keep) >= 3 else points


def _curve_ring(points):
    """Fit one closed ring in the normalized 100-unit frame, preserving winding."""
    loop = [complex(*point) for point in points]
    loop.append(loop[0])
    arc = [0.0]
    for a, b in zip(loop, loop[1:]):
        arc.append(arc[-1] + abs(b-a))

    def sample(distance):
        i = bisect_right(arc, distance) - 1
        return loop[i] + (loop[i+1]-loop[i]) * (distance-arc[i]) / (arc[i+1]-arc[i])

    # Sample by distance so horizontal, vertical and diagonal edges get equal weight.
    # Limit the blur on small features such as eyes and counters.
    length = arc[-1]
    sigma = min(1.05, length / 27)
    count = max(12, round(length / (1.55 * sigma)))
    if count > 24000:
        raise ValueError("curve too complex, simplify the source or crop excess width")
    size = count * 8
    ring = [sample(i * length / size) for i in range(size)]
    weights = [(i, exp(-0.5 * (i * length / size / sigma)**2)) for i in range(-18, 19)]
    total = sum(weight for _, weight in weights)
    knots = [sum(ring[(i+j) % size] * weight for j, weight in weights) / total
             for i in range(0, size, 8)]

    # Convert the periodic uniform cubic B-spline into closed SVG Bezier segments.
    def xy(z):
        return z.real, z.imag

    controls = []
    for i, b in enumerate(knots):
        c, d = knots[(i+1) % count], knots[(i+2) % count]
        controls.append((*xy((2*b+c)/3), *xy((b+2*c)/3), *xy((b+4*c+d)/6)))
    return draw(controls[-1][-2:], *controls)


def _vtrace(rings, width, height):
    """Rebuild a binary mask after the shared island and hole filter."""
    try:
        import vtracer
    except ImportError as exc:
        raise ValueError("the vtracer backend requires vtracer==1.0.0") from exc
    if getattr(vtracer, "__version__", None) != "1.0.0":
        raise ValueError("expected vtracer==1.0.0")
    crossings = [[] for _ in range(height)]
    for ring in rings:
        # _loops preserves every unit edge of the sampled pixel grid.
        for (x, y), (_, v) in zip(ring, ring[1:] + ring[:1]):
            if y != v:
                crossings[int(min(y, v))].append(int(x))
    rgba = bytearray(b"\xff" * (4 * width * height))
    for y, row in enumerate(crossings):
        row.sort()
        for left, right in zip(row[::2], row[1::2]):
            start = y * width
            rgba[4*(start+left):4*(start+right)] = b"\0\0\0\xff" * (right-left)
    config = vtracer.Config.bw()
    config.filter_speckle = 0
    config.optimize = 0  # Absolute paths in the original pixel frame.
    svg = ET.fromstring(vtracer.convert_pixels(bytes(rgba), width, height, config))
    paths = []
    for node in svg:
        if node.tag != "{http://www.w3.org/2000/svg}path" or "transform" in node.attrib:
            raise ValueError("unexpected VTracer SVG geometry")
        paths.append(node.attrib["d"].replace(",", " "))
    if not paths:
        raise ValueError("VTracer returned no paths for a visible ink")
    return " ".join(paths)


def trace_png(path, palette, center, height, *, background=None, resolution=256,
              tolerance=1, smooth=0, min_area=4, backend="builtin"):
    """Map source hex samples to Yuzu IDs. Return layers and counts of removed rings."""
    return _trace(_png(path), palette, center, height, background=background,
                  resolution=resolution, tolerance=tolerance, smooth=smooth, min_area=min_area,
                  backend=backend)


def trace_ink(path, ink, center, height, *, resolution=512, min_area=6):
    """Trace a single transparent motif using its alpha mask and compact curve coordinates."""
    width, source_height, channels, rows = _png(path)
    if channels != 4:
        raise ValueError("Expected RGBA artwork with a transparent background")
    pixels = tuple(rows)
    if not any(min(row[3::4]) < 128 for row in pixels):
        raise ValueError("Opaque artwork needs an explicit background with trace_png")
    layers, removed = _trace((width, source_height, channels, pixels), {"ffffff": ink},
                             center, height, resolution=resolution, min_area=min_area,
                             backend="curves")
    # Curves uses absolute M/C coordinates in a 100-unit-high frame. Scale the
    # viewBox with the path so integer rounding keeps the same physical size.
    def compact(value):
        return str(round(float(value) * 10))

    layer = layers[0]
    layer["vectDef"] = re.sub(r"-?\d+(?:\.\d+)?", lambda m: compact(m[0]), layer["vectDef"])
    layer["vectViewbox"] = " ".join(compact(v) for v in layer["vectViewbox"].split())
    return layers, removed


class SpriteSheet:
    """Decode once. Trace independent cells or adjusted pixel bounds without resizing."""

    def __init__(self, path, columns, rows):
        w, h, channels, pixels = _png(path)
        if (type(columns) is not int or type(rows) is not int
                or not 1 <= columns <= w or not 1 <= rows <= h):
            raise ValueError("grid dimensions must be positive integers within the PNG")
        self.width, self.height = w, h
        self.columns, self.rows = columns, rows
        self._channels = channels
        self._pixels = tuple(pixels)

    def cell(self, column, row):
        """Return half-open bounds. Integer division assigns every pixel exactly once."""
        if (type(column) is not int or type(row) is not int
                or not 0 <= column < self.columns or not 0 <= row < self.rows):
            raise ValueError("cell outside sprite sheet")
        return (column*self.width//self.columns, row*self.height//self.rows,
                (column+1)*self.width//self.columns, (row+1)*self.height//self.rows)

    def trace(self, bounds, palette, center, height, *, margin=1, **options):
        """Check the full-resolution gutter before tracing a region at its own resolution."""
        if len(bounds) != 4 or any(type(v) is not int for v in bounds):
            raise ValueError("expected integer left, top, right, bottom")
        x, y, right, bottom = bounds
        if not (0 <= x < right <= self.width and 0 <= y < bottom <= self.height):
            raise ValueError("invalid sprite bounds")
        w, h, n = right-x, bottom-y, self._channels
        if type(margin) is not int or not 0 <= 2*margin < min(w, h):
            raise ValueError("margin must leave room for the subject")
        pixels = (memoryview(self._pixels[j])[x*n:right*n] for j in range(y, bottom))
        try:
            return _trace((w, h, n, pixels), palette, center, height, margin=margin, **options)
        except ValueError as exc:
            raise ValueError(f"sprite {bounds}: {exc}") from exc


def _trace(source, palette, center, height, *, background=None, resolution=256,
           tolerance=1, smooth=0, min_area=4, margin=0, backend="builtin"):
    if backend not in ("builtin", "curves", "vtracer"):
        raise ValueError("expected builtin, curves or vtracer backend")
    if backend != "builtin" and (smooth or tolerance != 1):
        raise ValueError("smooth and tolerance are built-in tracer options")
    w, h, channels, rows = source
    _positive(height, resolution, min_area)
    if (type(resolution) is not int or resolution > 512 or not 0 <= smooth <= 1
            or not 0 <= tolerance <= 8 or not 1 <= len(palette) <= 16):
        raise ValueError("check tracing settings and supply 1 to 16 ink samples")
    samples = dict(palette)
    if background is not None:
        samples[background] = None
    if len(samples) <= len(palette) and background is not None:
        raise ValueError("background must differ from ink samples")
    colors = [(bytes.fromhex(k.lstrip("#")), v) for k, v in samples.items()]
    if len({rgb for rgb, _ in colors}) != len(colors) or any(len(rgb) != 3 for rgb, _ in colors):
        raise ValueError("expected distinct six-digit sample colors")
    # Integer ceiling prevents an extra sample from floating-point roundoff.
    longest = max(w, h)
    target = min(resolution, longest)
    cols, lines = ((n*target + longest-1)//longest for n in (w, h))
    xs = [((2*i+1)*w//(2*cols))*channels for i in range(cols)]
    ys = {(2*j+1)*h//(2*lines) for j in range(lines)}
    edges = {ink: set() for ink in palette.values()}
    cache = {}

    def ink_at(row, i):
        if channels == 4 and row[i+3] < 128:
            return None
        rgb = bytes(row[i:i+3])
        if rgb not in cache:
            cache[rgb] = min(colors, key=lambda item: sum((a-b)**2 for a, b in zip(rgb, item[0])))[1]
        return cache[rgb]

    y = 0
    for j, row in enumerate(rows):
        if margin:
            strips = (range(w),) if j < margin or j >= h-margin else (range(margin), range(w-margin, w))
            for strip in strips:
                for x in strip:
                    if ink_at(row, x*channels) is not None:
                        raise ValueError(f"ink in margin at ({x}, {j}), check crop and background")
        if j not in ys:
            continue
        for x, i in enumerate(xs):
            ink = ink_at(row, i)
            if ink is None:
                continue
            boundary = edges[ink]
            corners = [(x,y), (x+1,y), (x+1,y+1), (x,y+1)]
            for a, b in zip(corners, corners[1:]+corners[:1]):
                if (b, a) in boundary:
                    boundary.remove((b, a))
                else:
                    boundary.add((a, b))
        y += 1
        if sum(map(len, edges.values())) > 24000:
            raise ValueError("too much edge detail, simplify the source or lower resolution")
    layers, removed = [], {}
    for ink, boundary in edges.items():
        parts = []
        if not boundary:
            continue
        outline = _loops({((x*GRID, y*GRID), (u*GRID, v*GRID))
                          for (x, y), (u, v) in boundary})
        for ring in outline.contours:
            pts = [segment[0] for segment in ring]
            area = abs(sum(x*v-u*y for (x,y),(u,v) in zip(pts, pts[1:]+pts[:1])))/2
            if area < min_area:
                removed[ink] = removed.get(ink, 0)+1
                continue
            if backend == "vtracer":
                parts.append(pts)
                continue
            simplified = _simplify(pts, 0 if backend == "curves" else tolerance)
            knots = [(x*100*w/(cols*h), y*100/lines) for x,y in simplified]
            if backend == "curves":
                parts.append(_curve_ring([(round(x, 4), round(y, 4)) for x, y in knots]))
                continue
            parts.append(silhouette(knots, smooth=smooth) if smooth else draw(*knots))
        if parts and backend == "vtracer":
            layer = vector(center, _vtrace(parts, cols, lines), height, ink)
            layer["vectViewbox"] = f"0 0 {cols} {lines}"
            layers.append(layer)
        elif parts:
            layers.append(vector(center, combine(*parts), height, ink, span=round(100*w/h, 4)))
    if not layers:
        raise ValueError("no visible artwork, check background, palette and minimum area")
    return layers, removed
