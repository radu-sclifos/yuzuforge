"""Plan novelty caps on the main board and render original artwork."""
from copy import deepcopy

from compatibility import arrange_spares
from design_checks import contrast
from illustration import DETAILS, THEMES, GLINT, bands, orbital, vector

COUNTS = {61: (3, 7, 13), 68: (3, 8, 15), 81: (4, 10, 18),
          87: (4, 10, 19), 100: (5, 12, 22), 104: (5, 13, 23), 108: (5, 13, 23)}
LEVELS = ("subtle", "balanced", "bold")
PRIORITY = ("esc enter space backspace arrow-up arrow-left arrow-down arrow-right tab "
            "caps-lock shift alt ctrl super fn home end del page-up page-down menu ins").split()

# Original 100-unit silhouettes. The compass needle always points to the key direction.
STAR = "M50 0L60 37L100 50L60 63L50 100L40 63L0 50L40 37Z"
SUN = "M50 2A48 48 0 1 1 50 98A48 48 0 1 1 50 2Z"
PINE = "M50 2L83 48H70L94 82H57V99H43V82H6L30 48H17Z"
PEAK = "M0 85L36 22L54 50L72 26L100 85ZM26 55L36 48L46 55L36 37Z"
RIDGE = "M0 95L45 48L64 67L116 6L167 64L201 32L261 95ZM86 60L112 46L124 55L133 48L116 26Z"
SYMBOLS = {
    "esc": STAR, "enter": "M95 9V65H41V89L3 57L41 25V49H79V9Z",
    "backspace": "M0 50L38 15V37H98V63H38V85Z",
    "tab": "M0 40H45V20L78 50L45 80V60H0ZM84 15H98V85H84Z",
    "shift": "M2 57L50 5L98 57H70V95H30V57ZM43 79H57V48H43Z",
    "caps-lock": "M4 64L50 6L96 64ZM12 76H88V92H12Z",
    "home": "M0 49L50 5L100 49H85V95H61V63H39V95H15V49Z",
    "super": PINE, "ctrl": PEAK, "alt": STAR, "fn": SUN,
}


def needle(direction):
    turns = ["up", "right", "down", "left"].index(direction)
    def point(x, y):
        for _ in range(turns):
            x, y = 100 - y, x
        return f"{x} {y}"
    return "M" + "L".join(point(x, y) for x, y in
                          [(50, 0), (93, 91), (50, 69), (7, 91)]) + "Z"


def alpine(key, width, ink, accent):
    label = key["labelId"]
    center = width * 19.05 / 2 + 0.1
    layers = []

    def draw(path, dx=0, height=6, color=ink, span=100):
        layers.append(vector(center, path, height, color, span, dx))

    if label == "space" and width >= 4:
        draw(SUN, height=6.6, color=accent)
        for side in (-1, 1):
            draw(RIDGE, side * 13, 6, span=261)
            draw(PINE, side * 25, 5)
            draw(STAR, side * 31, 3, accent)
    elif label == "enter" and width >= 2:
        # One continuous scene. Reverse-wound windows reveal the cap color.
        draw(
            "M2 41Q172 31 338 1L338 6Q172 36 2 46Z "
            "M128 25L170 20L171 30L155 32L155 39L166 45H179"
            "Q187 45 189 54L193 77Q194 86 187 90L173 97H133L119 90"
            "Q112 86 113 77L117 54Q119 45 127 45H151L147 42V33L129 35Z "
            "M127 53L123 73H139V53Z M145 53V73H161V53Z M167 53V73H183L179 53Z "
            "M134 82L140 87H166L172 82Z "
            "M2 56L21 63L31 59L54 74L65 72L84 86L106 98H2Z "
            "M10 69L32 83L47 85L30 73L23 74Z "
            "M199 98L220 84L233 80L253 59L263 63L292 32L305 42L322 23L338 17V98Z "
            "M245 82L263 76L280 63L287 67L296 47L264 71L254 68Z "
            "M298 79L317 67L329 40L309 58L311 62Z",
            height=min(9.6, width * 4.3), span=340)
    elif label == "backspace" and width >= 2:
        # A comet with a left-facing head and three tapering trails.
        draw(STAR, -7, 7)
        draw("M0 28L208 6L20 42ZM25 50L230 57L20 65ZM0 72L164 92L19 87Z",
             4, 6, accent, 230)
    elif label == "shift" and width >= 1.5:
        draw(RIDGE, -1.9, height=min(8, width * 3.5), span=261)
        draw(STAR, min(12, width * 5), 3, accent)
    elif label == "tab" and width >= 1.5:
        draw("M0 50L65 3V31L39 50L65 69V97ZM80 50L145 3V31L119 50L145 69V97Z",
             -3, 5.4, span=145)
        draw(SUN, 5, 3.6, accent)
    elif label == "caps-lock" and width >= 1.5:
        draw(PINE, -5.8, 4.2)
        draw(PINE, height=7, color=accent)
        draw(PINE, 5.8, 4.2)
    elif label == "end":
        draw("M2 57A48 48 0 0 1 98 57ZM8 66H92V74H8ZM25 83H75V91H25Z")
    elif width >= 1.75:
        draw(SYMBOLS.get(label, PEAK), height=6)
        for side in (-1, 1):
            draw(STAR, side * width * 4, 3, accent)
    else:
        draw(SYMBOLS.get(label, STAR), height=7)
    return layers


def select(board, level, targets):
    by_id = {key["id"]: key for key in board}
    if not isinstance(targets, list) or not all(isinstance(t, str) and t in by_id for t in targets):
        raise ValueError("noveltyKeys must list main board IDs")
    if len(set(targets)) != len(targets):
        raise ValueError("duplicate novelty target")
    n = len(board)
    if type(level) is int:
        count = level
    elif isinstance(level, str) and level.lower() == "none":
        count = 0
    elif isinstance(level, str) and level.lower() in LEVELS:
        counts = COUNTS.get(n, tuple(round(n * rate) for rate in (.05, .12, .22)))
        count = counts[LEVELS.index(level.lower())]
    else:
        raise ValueError("novelties must be none, subtle, balanced, bold or an integer")
    if not len(targets) <= count <= n:
        raise ValueError("novelty count outside target and board limits")
    order = dict.fromkeys(targets)
    # First include each role once, except for paired Shift and Alt.
    roles = PRIORITY
    if not targets and count in (5, 6, 7) and any(k["labelId"] == "arrow-up" for k in board):
        roles = [role for role in PRIORITY if not role.startswith("arrow-")]
    for role in roles:
        matches = sorted((k for k in board if k["labelId"] == role), key=lambda k: k["x"])
        for key in matches[:2 if role in ("shift", "alt") else 1]:
            order[key["id"]] = None
    for key in sorted(board, key=lambda k: (k["labelId"] not in PRIORITY,
                                           k["y"], k["x"])):
        order[key["id"]] = None
    return [by_id[uid] for uid in list(order)[:count]]


def render(key, width, theme, detail, ink, accent, light):
    label = key["labelId"]
    center = width * 9.525 + 0.1
    if label.startswith("arrow-"):
        return [vector(center, needle(label[6:]), 6.8, ink)]
    if detail == "experimental":
        return bands(center, width, ink, accent, light)
    if detail == "minimal":
        symbol = SYMBOLS.get(label, PEAK) if theme == "alpine" else GLINT
        if width >= 1.75:
            distance = width * 5
            return [vector(center, symbol, 6, ink)] + [
                vector(center, "M0 42H180V58H0Z", 3, ink, 180, sign * distance)
                for sign in (-1, 1)]
        return [vector(center, symbol, 6, ink)]
    if theme == "orbital":
        return orbital(label, width, ink, accent, light, detail == "illustrated")
    layers = alpine(key, width, ink, accent)
    if detail == "illustrated":
        # Add framing only where the physical key leaves enough clear space.
        edge = width * 9.525 - 6.5
        for sign in (-1, 1):
            if all(abs(layer["x"] - center - sign * edge) >
                   float(layer["vectViewbox"].split()[2]) * layer["vectScale"] * .0009525 + 2
                   for layer in layers):
                layers.append(vector(center, GLINT, 2.7, light, dx=sign * edge))
    return layers


def apply_novelties(data, recipe, sizes, colors, board_count=None):
    keys = data["layoutKeys"]
    board = keys[:board_count]
    mode = recipe.get("noveltyMode", "integrated")
    if mode not in ("integrated", "extras", "both"):
        raise ValueError("invalid noveltyMode")
    targets = recipe.get("noveltyKeys", [])
    chosen = select(board, recipe.get("novelties", "subtle"), targets)
    art = recipe.get("noveltyArt", {})
    selected = {k["id"] for k in chosen}
    if not isinstance(art, dict) or art.keys() - selected:
        raise ValueError("noveltyArt must target selected keys")
    theme = recipe.get("noveltyTheme", "alpine")
    detail = recipe.get("noveltyDetail", "detailed")
    overrides = recipe.get("noveltyDetails", {})
    if theme not in THEMES or detail not in DETAILS:
        raise ValueError(f"expected noveltyTheme in {THEMES} and noveltyDetail in {DETAILS}")
    if not isinstance(overrides, dict) or overrides.keys() - selected:
        raise ValueError("noveltyDetails must target selected keys")
    if any(v not in DETAILS for v in overrides.values()) or overrides.keys() & art.keys():
        raise ValueError("invalid noveltyDetails or conflict with noveltyArt")
    for field in ("noveltyInk", "noveltyAccent", "noveltyLight"):
        if field in recipe and (not isinstance(recipe[field], str) or recipe[field] not in colors):
            raise ValueError(f"{field}: expected a catalog color ID")
    start = len(keys)
    for i, key in enumerate(chosen, 1):
        uid = key["id"]
        original = data["keys"][uid]
        decorated = original.copy()
        if uid in art:
            layers = deepcopy(art[uid])
            if not isinstance(layers, list) or not layers or not all(isinstance(l, dict) for l in layers):
                raise ValueError(f"{uid}: expected nonempty noveltyArt layers")
        else:
            bg = original["colorId"]
            if not isinstance(bg, str) or bg not in colors:
                raise ValueError(f"{uid}: unknown cap color")
            if original["layers"]:
                first = original["layers"][0]
                default = first.get("colorId") if isinstance(first, dict) else None
                if not isinstance(default, str) or default not in colors:
                    raise ValueError(f"{uid}.layers[0].colorId: expected a catalog color ID")
            else:
                candidates = ("GR002", "GR001") if theme == "orbital" else ("OG024", "GR001")
                default = max(candidates, key=lambda c: contrast(colors[c], colors[bg]))
            ink = recipe.get("noveltyInk", default)

            def secondary(field):
                if field not in recipe:
                    return ink
                value = recipe[field]
                return value if contrast(colors[value], colors[bg]) >= 3 else ink

            accent = secondary("noveltyAccent")
            light = secondary("noveltyLight")
            layers = render(key, sizes[key["sizeId"]]["width"], theme,
                            overrides.get(uid, detail), ink, accent, light)
        decorated["layers"] = layers
        for j, layer in enumerate(layers):
            layer["id"] = f"NV{uid}L{j}"
        if mode != "extras":
            data["keys"][uid] = decorated
        if mode != "integrated":
            spare = f"NV{i:03}"
            if spare in data["keys"]:
                raise ValueError(f"duplicate spare ID {spare}")
            keys.append(dict(key, id=spare))
            data["keys"][spare] = decorated if mode == "extras" else original
            data["keyTemplates"][spare] = data["keyTemplates"][uid]
    if len(keys) > start:
        arrange_spares(keys, start, sizes)
    return len(chosen)
