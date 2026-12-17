"""Suggest real catalog swatches for an explicitly requested case match."""
import colorsys
import math
import re

from design_checks import contrast, luminance

STYLES = ("harmony", "contrast", "accent", "monochrome", "complementary")


def rgb(value):
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", value):
        raise ValueError("expected a six-digit RGB hex color")
    return tuple(c / 255 for c in bytes.fromhex(value.lstrip("#")))


def match_case(colors, case, style, accent=None):
    if style not in STYLES:
        raise ValueError("unknown case style")
    if accent and style != "accent":
        raise ValueError("use accent style for hardware accent matching")
    if style == "accent" and not accent:
        raise ValueError("accent style needs the hardware accent color")
    base = rgb(case)
    hue, _, sat = colorsys.rgb_to_hls(*base)
    opposite = (hue + 0.5) % 1
    neutral = max(base) - min(base) < 0.04 or sat < 0.08
    if neutral:
        hue, opposite, sat = 0.60, 0.10, 0.0
    bright = luminance(case) > 0.35
    field = 0.79 if bright else 0.27
    if style == "contrast":
        field = 0.20 if bright else 0.90
    if style == "complementary":
        hue = opposite
    saturation = 0 if style == "monochrome" and neutral else min(sat, 0.38)
    if style == "complementary":
        saturation = max(0.35, saturation)
    accent_target = colorsys.hls_to_rgb(hue, 0.46 if field > 0.5 else 0.74, max(0.55, sat))
    if style == "monochrome":
        accent_target = colorsys.hls_to_rgb(hue, 1 - field, sat)
    if accent:
        accent_target = rgb(accent)

    swatches = {cid: rgb(value) for cid, value in colors.items()}
    chosen = set()

    def nearest(target):
        return min((cid for cid in colors if cid not in chosen),
                   key=lambda cid: (math.dist(swatches[cid], target), cid))

    case_id = nearest(base)
    legend = ("GR001", "GR002")
    hardware = nearest(accent_target) if accent else None
    if hardware:
        chosen.add(hardware)
    pairs = {}
    for role, target in (("alphas", colorsys.hls_to_rgb(hue, field, saturation)),
                         ("modifiers", colorsys.hls_to_rgb(hue, field - 0.17 if field > 0.5 else field + 0.17, saturation)),
                         ("accent", accent_target)):
        cap = hardware if role == "accent" and hardware else nearest(target)
        chosen.add(cap)
        ink = max(legend, key=lambda cid: contrast(colors[cid], colors[cap]))
        pairs[role] = (cap, ink, contrast(colors[cap], colors[ink]))
    return case_id, pairs
