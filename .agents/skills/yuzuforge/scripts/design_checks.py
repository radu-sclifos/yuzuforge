"""Heuristic checks for Yuzu color pairs and Cherry top surfaces."""
from collections import Counter
import math
import re
import unicodedata


def luminance(rgb):
    def linear(channel):
        v = channel / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = bytes.fromhex(rgb.lstrip("#"))
    return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)


def contrast(a, b):
    dark, light = sorted((luminance(a), luminance(b)))
    return (light + 0.05) / (dark + 0.05)


def find_swatches(target, colors, background, minimum):
    """Rank the catalog by RGB distance after optional contrast filtering."""
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", target):
        raise ValueError("expected a six-digit RGB hex color")
    if background is not None and background not in colors:
        raise ValueError(f"unknown background color: {background}")
    if not 1 <= minimum <= 21:
        raise ValueError("min-contrast must be between 1 and 21")
    requested = bytes.fromhex(target.lstrip("#"))
    matches = []
    for cid, rgb in colors.items():
        ratio = contrast(rgb, colors[background]) if background is not None else None
        if ratio is None or ratio >= minimum:
            distance = math.dist(requested, bytes.fromhex(rgb.lstrip("#")))
            matches.append((distance, cid, rgb, ratio))
    if not matches:
        raise ValueError("no catalog color meets the requested contrast")
    return sorted(matches)[:5]


def palette_report(data, colors):
    caps = Counter(cap["colorId"] for cap in data["keys"].values())
    pairs = Counter((cap["colorId"], layer["colorId"])
                    for cap in data["keys"].values() for layer in cap["layers"])
    for cid, count in caps.most_common():
        yield f"CAP {cid} {colors[cid]}  {count} keys"
    for bg, fg in sorted(pairs, key=lambda pair: contrast(colors[pair[0]], colors[pair[1]])):
        ratio = contrast(colors[bg], colors[fg])
        yield f"PAIR {fg} {colors[fg]} on {bg} {colors[bg]}  {ratio:.2f}:1  {pairs[bg, fg]} layers"


def glyph_width(char):
    if unicodedata.combining(char):
        return 0
    if unicodedata.east_asian_width(char) in ("W", "F"):
        return 1
    if char in "ilI!.'|, :;":
        return 0.31
    if char in "mwMW@%":
        return 0.86
    return 0.62 if char.isupper() else 0.55


def polygon_boxes(path):
    # Separate closed, absolute, straight-edged subpaths. This preserves the
    # empty space between the two arrows framing the reference Tab legend.
    if not re.fullmatch(r"[MLHVZ0-9.,+\s-]+", path):
        return []
    boxes = []
    for part in path.strip().split("Z"):
        if not part.strip():
            continue
        points = []
        for cmd, args in re.findall(r"([MLHV])([^MLHV]*)", part):
            try:
                values = [float(s) for s in args.replace(",", " ").split()]
            except ValueError:
                return []
            if not all(math.isfinite(v) for v in values):
                return []
            if cmd in "ML" and len(values) == 2:
                x, y = values
            elif points and cmd in "HV" and len(values) == 1:
                x, y = points[-1]
                if cmd == "H":
                    x = values[0]
                else:
                    y = values[0]
            else:
                return []
            points.append((x, y))
        if len(points) < 3:
            return []
        xs, ys = zip(*points)
        boxes.append((min(xs), min(ys), max(xs), max(ys)))
    return boxes


def layer_boxes(layer, height):
    x, y = layer["x"], height / 2 + layer["y"]
    if "textLabel" in layer:
        size = layer["textSize"]
        lines = layer["textLabel"].split("\n")
        width = size * max(sum(map(glyph_width, line)) for line in lines)
        half = size * (0.4 + (len(lines) - 1) * 0.55)
        anchor = {"left": 0, "center": 0.5, "right": 1}[layer.get("alignX", "center")]
        left = x - anchor * width
        return [(left, y - half, left + width, y + half)]

    vx, vy, w, h = map(float, layer["vectViewbox"].replace(",", " ").split())
    # vectScale matches a percentage of one unit of height in both reference sets.
    scale = layer["vectScale"] * 0.1905 / h
    left, top = x - (vx + w / 2) * scale, y - (vy + h / 2) * scale
    boxes = polygon_boxes(layer["vectDef"]) or [(vx, vy, vx + w, vy + h)]
    return [(left + a * scale, top + b * scale, left + c * scale, top + d * scale)
            for a, b, c, d in boxes]


def intersects(a, b):
    return (min(a[2], b[2]) - max(a[0], b[0]) > 0.35 and
            min(a[3], b[3]) - max(a[1], b[1]) > 0.35)


def inspect_layers(data, colors, outlines, sizes, minimum):
    if data["keycapProfileId"] != "cherry":
        yield "FIT: layer geometry unchecked outside the Cherry reference profile"
    for key in data["layoutKeys"]:
        uid, size = key["id"], key["sizeId"]
        if uid not in data["keys"]:
            continue
        cap = data["keys"][uid]
        bg = cap["colorId"]
        surface = outlines.get((size, key["rowNumber"]))
        previous = []
        for index, layer in enumerate(cap["layers"]):
            lid = layer.get("id", f"index {index}")
            path = f"$.keys.{uid}.layers[{index}] ({lid})"
            fg = layer["colorId"]
            ratio = contrast(colors[fg], colors[bg])
            if fg == bg:
                yield f"CONTRAST {path}: same color as keycap ({fg}, 1:1)"
            elif ratio < minimum:
                yield f"CONTRAST {path}: {fg} on {bg} is {ratio:.2f}:1, below {minimum:g}:1"
            if data["keycapProfileId"] != "cherry" or not surface:
                continue
            if "x" not in layer or "y" not in layer:
                yield f"FIT {path}: position left to Playground, inspect manually"
                continue
            if (layer.get("lockX") != "left" or layer.get("alignX", "center") not in
                    ("left", "center", "right") or layer.get("lockY") or layer.get("rotation")):
                yield f"FIT {path}: unsupported anchor or rotation, inspect manually"
                continue
            boxes = layer_boxes(layer, sizes[size]["height"] * 19.05)
            if not all(math.isfinite(v) for box in boxes for v in box):
                yield f"FIT {path}: numeric range exceeds geometry estimate"
                continue
            x, y = surface["x"], surface["y"]
            for a, b, c, d in boxes:
                if max(x - a, y - b, c - x - surface["width"], d - y - surface["height"]) > 0.4:
                    yield f"FIT {path}: estimated bounds exceed the key top, review position and scale"
                    break
            for other, regions in previous:
                if any(intersects(first, second) for first in boxes for second in regions):
                    yield f"OVERLAP {path}: estimated overlap with layer {other}, review spacing"
            previous.append((lid, boxes))
