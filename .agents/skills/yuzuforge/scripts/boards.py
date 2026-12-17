"""Offline model lookup, reusable geometry variants and cap inventory checks."""
from collections import Counter
import unicodedata


FORMATS = {"60percent": "ansi-60", "65percent": "ansi-65", "75percent": "ansi-75",
           "tkl": "ansi-tkl", "full-size": "ansi-104"}
# Derive only the differences from an existing board. The layout IDs stay stable.
PROFILES = {
    "athena75": {
        "name": "Athena75",
        "base": "ansi-75",
        "remove": ("BGN014",),
        "navigation": ("BGN029", "BGN044", "BGN058", "BGN072"),
        "installed": ("end@3", "page-up@1", "page-down@2"),
        "spares": ("home@1", "page-up@2", "page-down@3", "end@4"),
    },
}


def apply_profile(data, profile):
    data["name"] = profile["name"]
    keys = data["layoutKeys"]
    for uid in profile["remove"]:
        del data["keys"][uid], data["keyTemplates"][uid]
    keys[:] = [key for key in keys if key["id"] in data["keys"]]
    by_id = {key["id"]: key for key in keys}
    rows = sorted({key["y"] for key in keys})
    for uid, y in zip(profile["navigation"], rows):
        row = next(key["rowNumber"] for key in keys if key["y"] == y)
        by_id[uid].update(x=15.25, y=y, rowNumber=row)


def normalized(value):
    return "".join(c for c in unicodedata.normalize("NFKD", value.casefold()) if c.isalnum())


def search_boards(query, catalog):
    """Rank complete names before partial matches. Never infer coordinates from a slug."""
    term = normalized(query)
    if not term:
        raise ValueError("enter a keyboard name, slug or size")
    size = {"40": "40percent", "fullsize": "full-size", "60": "60percent", "65": "65percent", "75": "75percent",
            "100": "full-size"}.get(term, term)
    by_size = query.strip().endswith("%") or term in {"tkl", "fullsize"}
    results = []
    for slug, info in PROFILES.items():
        name = normalized(info["name"])
        if (FORMATS.get(size) == info["base"] if by_size else term in name):
            results.append((0 if by_size or term == name else 3, slug,
                            f'{info["name"]} | local profile | --layout {slug}'))
    seen = set()
    for entry in catalog:
        slug = entry["slug"]
        form = entry["formFactor"]
        if by_size and form != size:
            continue
        identity = (slug, form, entry["split"], entry["ortho"])
        if identity in seen:
            continue
        seen.add(identity)
        names = (normalized(entry["name"]), normalized(slug))
        if term in names:
            rank = 1
        elif size == form or any(n.endswith(term) for n in names):
            rank = 2
        elif any(term in n for n in names):
            rank = 4
        else:
            continue
        flags = [f for f in ("split", "ortho") if entry[f]]
        preset = FORMATS.get(form) if not flags else None
        hint = f"generic candidate {preset}" if preset else "check geometry"
        kind = ", ".join([form or "unclassified", *flags])
        results.append((rank, slug, f'{entry["name"]} | {slug} | {kind} | {hint}'))
    return [line for _, _, line in sorted(results)]


def check_coverage(kit, board, sculpted):
    """Compare physical inventories by label, size and multiplicity, independent of placement."""
    if kit["keycapProfileId"] != board["keycapProfileId"]:
        raise ValueError("incompatible keycap profiles")

    def inventory(data):
        return Counter((k["labelId"], k["sizeId"], k["rowNumber"] if sculpted else None)
                       for k in data["layoutKeys"])

    missing = inventory(board) - inventory(kit)
    if missing:
        detail = [f"{count} x {label} {size}" + (f" R{row}" if sculpted else "")
                  for (label, size, row), count in sorted(missing.items())]
        raise ValueError("missing caps: " + ", ".join(detail))
