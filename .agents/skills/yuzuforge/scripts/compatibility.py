"""Build detached compatibility rows from existing YuzuForge keycaps."""
from copy import deepcopy


MAC = ("cmd:1.25u", "opt:1.25u", "opt:1.25u", "cmd:1.25u")
STANDARD = ("shift:1.75u", "ctrl", "alt", "super", "fn", "fn:1.25u")
COMPACT = ("shift:2.75u", "alt:1.25u", "ctrl:1.25u", "fn:1.25u", "super")
FULL = STANDARD + ("numpad-0", "numpad-plus@2")
# A token specifies label, optional size after ":" and Cherry row after "@".
# Default to 1u and R4. Duplicates intentionally supply left/right pairs.
EXTRAS = {
    "ansi-60": ("tilde@1", "caps-lock:1.75us@3", "menu:1.25u") + STANDARD[:-1] + MAC,
    "ansi-65": ("tilde@1", "home@1", "end@2", "del@2", "page-up@3") + COMPACT + MAC,
    "ansi-75": ("del@2", "end@2", "end@3", "page-down", "f13@1",
                "shift:2.75u", "ctrl:1.25u", "ctrl", "alt", "super", "fn") + MAC + ("page-up@1", "page-down@2"),
    "ansi-tkl": ("caps-lock:1.75us@3", "f13@1") + STANDARD + MAC,
    "ansi-96": ("page-up@2", "page-down@3", "end", "numpad-0:2u", "numpad-plus@2") + COMPACT + MAC,
    "ansi-104": FULL + MAC,
    "ansi-108": FULL + MAC,
}


def arrange_spares(keys, board_count, sizes):
    """Keep IDs and row profiles intact while separating sculpted rows on screen."""
    board = keys[:board_count]
    width = max(k["x"] + sizes[k["sizeId"]]["width"] for k in board)
    y = max(k["y"] + sizes[k["sizeId"]]["height"] for k in board) + 0.75
    x = height = 0
    current = None
    for key in sorted(keys[board_count:], key=lambda k: k["rowNumber"]):
        size = sizes[key["sizeId"]]
        if x and (current != key["rowNumber"] or x + size["width"] > width):
            y += height + 0.25
            x = height = 0
        current = key["rowNumber"]
        key.update(x=x, y=y)
        height = max(height, size["height"])
        x += size["width"] + 0.25


def add_extras(design, preset, pool, sizes, tokens=None):
    """Append alternatives without touching the selected board's keys or positions."""
    sources = {(k["labelId"], k["sizeId"]): k["id"] for k in pool["layoutKeys"]}
    keys = design["layoutKeys"]
    board_count = len(keys)
    for index, token in enumerate(EXTRAS[preset] if tokens is None else tokens, 1):
        spec, _, row = token.partition("@")
        label, _, size = spec.partition(":")
        size = size or "1u"
        source = sources[label, size]
        uid = f"SP{index:03}"
        keys.append(dict(id=uid, labelId=label, sizeId=size, rowNumber=int(row or 4)))
        cap = deepcopy(pool["keys"][source])
        for i, layer in enumerate(cap["layers"]):
            layer["id"] = f"{uid}L{i}"
        if preset == "ansi-75":
            # Match the original Bigne modifier palette before applying a recipe.
            cap["colorId"] = "BL010"
            for layer in cap["layers"]:
                layer["colorId"] = "OG024"
        design["keys"][uid] = cap
        design["keyTemplates"][uid] = pool["keyTemplates"][source]
    arrange_spares(keys, board_count, sizes)
    return design
