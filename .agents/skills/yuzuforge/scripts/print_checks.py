"""Conservative print review. Thresholds are internal estimates, not factory limits."""
from math import hypot
import re

from design_checks import polygon_boxes

DETAIL_MM = 0.25
TOKEN = re.compile(r"[A-Za-z]|[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?")
ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "C": 6, "A": 7, "Z": 0}


def material_name(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("material must be a nonempty name")
    return value.strip().upper()


def edges(path):
    """Read straight segments only. Skip curves while tracking their endpoints."""
    tokens = iter(TOKEN.findall(path))
    x = y = 0
    start = None
    for cmd in tokens:
        if cmd not in ARITY or (start is None and cmd != "M"):
            return
        try:
            values = [float(next(tokens)) for _ in range(ARITY[cmd])]
        except (ValueError, StopIteration):
            return
        if cmd == "Z":
            end = start
        elif cmd == "H":
            end = values[0], y
        elif cmd == "V":
            end = x, values[0]
        else:
            end = tuple(values[-2:])
        if cmd == "M":
            start = end
        elif cmd in "LHVZ":
            yield (x, y), end
        x, y = end


def thin_detail(path, scale):
    # Narrow islands and cutouts in closed, straight-sided artwork.
    for left, top, right, bottom in polygon_boxes(path):
        size = min(right - left, bottom - top) * scale
        if size < DETAIL_MM:
            return size
    # Compare sustained parallel edges, ignoring brief contacts at sharp tips.
    segments = []
    for (x, y), (a, b) in edges(path):
        length = hypot(a - x, b - y)
        if not length or length * scale < 0.5:
            continue
        ux, uy = (a - x) / length, (b - y) / length
        for (u, v), (p, q) in segments:
            d1 = (u - x) * uy - (v - y) * ux
            d2 = (p - x) * uy - (q - y) * ux
            if abs(d1 - d2) * scale > 0.03 or d1 * d2 <= 0:
                continue
            lo, hi = sorted(((u - x) * ux + (v - y) * uy, (p - x) * ux + (q - y) * uy))
            gap = max(abs(d1), abs(d2)) * scale
            if gap < DETAIL_MM and (min(hi, length) - max(lo, 0)) * scale >= 0.5:
                return gap
        if len(segments) >= 256:
            break
        segments.append(((x, y), (a, b)))
    return None


def print_review(data, material):
    material = material_name(material)
    if material != "PBT":
        yield (f"PRINT: {material} is unverified. Export remains dye-sub. Confirm material, "
               "process and detail limits with the supplier or use PBT before ordering.")
    for uid, cap in data["keys"].items():
        for i, layer in enumerate(cap["layers"]):
            where = f"PRINT {uid} layer {layer.get('id', i)}"
            if "textLabel" in layer:
                if layer["textSize"] < 2:
                    yield f"{where}: small lettering. Enlarge it or use a heavier face."
                continue
            width, height = map(float, layer["vectViewbox"].replace(",", " ").split()[-2:])
            scale = layer["vectScale"] * 0.1905 / height
            if min(width, height) * scale < 1:
                yield f"{where}: small vector frame. Enlarge the motif or simplify its silhouette."
            gap = thin_detail(layer["vectDef"], scale)
            if gap is not None:
                yield (f"{where}: estimated {gap:.2f} mm feature or gap below {DETAIL_MM} mm "
                       "review threshold. Thicken strokes or open up negative space.")
