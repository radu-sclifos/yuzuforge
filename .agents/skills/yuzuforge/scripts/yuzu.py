"""Offline Yuzu custom layout checks and template-based generation."""
import argparse
from copy import deepcopy
import json
import math
from pathlib import Path

from boards import PROFILES, apply_profile, check_coverage, search_boards
from case_matching import STYLES, match_case
from compatibility import EXTRAS, add_extras
from design_checks import find_swatches, inspect_layers, palette_report
from delivery import prepare, write_delivery

from print_checks import material_name, print_review
from novelties import apply_novelties

VERSION = "0.9.0"
PRESETS = (*EXTRAS, "universal-kit")
LAYOUTS = (*PRESETS, *PROFILES)
MODES = ("exact-fit", "compatibility-kit")
ASSETS = Path(__file__).resolve().parents[1] / "assets"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def finite(token):
    value = float(token)
    require(math.isfinite(value), f"invalid number {token}")
    return value


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
                      parse_constant=finite, parse_float=finite)


def catalog(name):
    return read(ASSETS / (name + ".json"))


def spare_tokens(layout):
    if layout not in PROFILES:
        return EXTRAS[layout]
    profile = PROFILES[layout]
    return tuple(token for token in EXTRAS[profile["base"]]
                 if token not in profile["installed"]) + profile["spares"]


def preset_design(layout, mode=None):
    require(layout in LAYOUTS, f"unknown layout: {layout}")
    require(mode is None or mode in MODES, f"unknown mode: {mode}")
    if layout == "universal-kit":
        require(mode != "exact-fit", "universal-kit includes extras; use ansi-108 for exact fit")
    requested = layout
    profile = PROFILES.get(layout)
    if profile:
        layout = profile["base"]
    data = catalog(f"layouts/{layout}")
    if profile:
        apply_profile(data, profile)
    if mode == "compatibility-kit" and layout != "universal-kit":
        add_extras(data, layout, catalog("layouts/universal-kit"), catalog("sizes"),
                   spare_tokens(requested))
    return data


def string(x):
    return isinstance(x, str) and bool(x.strip())


def number(x):
    return type(x) in (float, int) and abs(x) < 1e308


def positive(x):
    return number(x) and x > 0


def viewbox(value):
    if not string(value):
        return False
    try:
        coords = [finite(n) for n in value.replace(",", " ").split()]
    except ValueError:
        return False
    return len(coords) == 4 and coords[2] > 0 and coords[3] > 0


def same_layout(data, base):
    # Compare by ID so reordering alone does not affect the result.
    before = {key["id"]: key for key in base["layoutKeys"]}
    after = {key["id"]: key for key in data["layoutKeys"]}
    require(before.keys() == after.keys(), f"layout IDs changed: {sorted(before.keys() ^ after.keys())}")
    for uid, key in before.items():
        for field in ("x", "y", "rowNumber", "sizeId", "labelId"):
            require(key[field] == after[uid][field], f"layout changed: {uid}.{field}")


def check(obj, path, **rules):
    require(isinstance(obj, dict), f"{path}: expected object")
    for field, rule in rules.items():
        require(rule(obj.get(field)), f"{path}.{field}: missing or invalid {obj.get(field)!r}")


def check_recolor(data, base):
    """Allow only keycap and layer colors, name and author to change."""
    same_layout(data, base)

    def normalized(design):
        result = deepcopy(design)
        result.pop("name")
        result.pop("author")
        result["layoutKeys"].sort(key=lambda key: key["id"])
        for cap in result["keys"].values():
            cap.pop("colorId")
            for layer in cap["layers"]:
                layer.pop("colorId")
        return result

    before, after = normalized(base), normalized(data)
    require(before["keys"].keys() == after["keys"].keys(), "non-color change in $.keys")
    for uid in before["keys"]:
        require(before["keys"][uid] == after["keys"][uid], f"non-color change in $.keys.{uid}")
    for field in sorted(before.keys() | after.keys()):
        require(field in before and field in after and before[field] == after[field],
                f"non-color change in $.{field}")


def color_map():
    return {i["id"]: i["hex"] for i in catalog("colors")}


def check_localization(data):
    languages = {item["id"] for item in catalog("languages")}
    alphabets = catalog("sublegends")["layers"]
    if "language" in data:
        language = data["language"]
        require(language is None or (string(language) and language in languages),
                f"$.language: unknown language ID {language!r}")
    layers = data.get("layers", [])
    require(isinstance(layers, list), "$.layers: expected an array of sublegend IDs")
    for index, value in enumerate(layers):
        require(string(value) and value in alphabets, f"$.layers[{index}]: unknown sublegend ID {value!r}")


def validate(data, min_contrast=3.0, *, playground=False, material="PBT"):
    require(number(min_contrast) and 1 <= min_contrast <= 21, "min-contrast must be between 1 and 21")
    colors = color_map()
    profiles = {i["id"]: i for i in catalog("profiles")}
    labels = {i["labelId"] for i in catalog("labels")}
    sizes = catalog("sizes")
    outlines = {(i["sizeId"], i["rowNumber"]): i["top"] for i in catalog("outlines")}
    keyboards = {i["slug"] for i in catalog("layouts")} | {"customlayout"}
    warnings = []

    def color(v):
        return string(v) and v in colors

    check(data, "$", printType=lambda v: v == "dyesub",
          keycapProfileId=lambda v: string(v) and v in profiles,
          layoutKeys=lambda v: isinstance(v, list) and v,
          keys=lambda v: isinstance(v, dict))
    for field in ("name", "author", "keyboard", "language"):
        require(field in data, f"$.{field}: required field missing")
    for field in ("name", "author", "keyboard", "designUrl"):
        value = data.get(field)
        if playground and value is None:
            continue
        require(isinstance(value, str) if field == "author" else string(value),
                f"$.{field}: missing or invalid string")
    templates = data.get("keyTemplates", {} if playground else None)
    require(isinstance(templates, dict), "$.keyTemplates: expected object")
    for field in ("mods", "extensions", "layers"):
        values = data.get(field, [] if playground else None)
        require(isinstance(values, list) and all(string(v) for v in values),
                f"$.{field}: expected array of strings")
        if values and field != "layers":
            warnings.append(f"$.{field}: contents unchecked")
    check_localization(data)
    profile = data["keycapProfileId"]
    if not profiles[profile]["isAvailable"]:
        warnings.append(f"{profile}: unavailable in snapshot")
    if data["keyboard"] is not None and data["keyboard"] not in keyboards:
        warnings.append("unknown keyboard slug")
    if profile != "cherry" or data.get("designUrl") not in (None, "cherry-default"):
        warnings.append("profile / printType / designUrl combination unverified")
    ids, layers, boxes = set(), set(), []
    display_rows = {}
    for index, key in enumerate(data["layoutKeys"]):
        path = f"$.layoutKeys[{index}]"
        check(key, path, id=string, labelId=lambda v: string(v) and v in labels,
              sizeId=lambda v: string(v) and v in sizes,
              rowNumber=lambda v: type(v) is int, x=number, y=number)
        uid, size, row = key["id"], key["sizeId"], key["rowNumber"]
        require(uid not in ids, f"{path}.id: duplicate {uid}")
        ids.add(uid)
        if profile == "cherry" and (size, row) not in outlines:
            warnings.append(f"{path}: no outline for {size} row {row}")
        x, y = key["x"], key["y"]
        if profiles[profile]["isSculpted"]:
            display_rows.setdefault(y, {}).setdefault(row, uid)
        right, bottom = x + sizes[size]["width"], y + sizes[size]["height"]
        for other, left, top, r, b, shape in boxes:
            if min(right, r) - max(x, left) > 1e-8 and min(bottom, b) - max(y, top) > 1e-8:
                message = f"bounding boxes overlap: {uid}, {other}"
                require("enter" in (shape, size), message)
                warnings.append(message)
        boxes.append((uid, x, y, right, bottom, size))
    for y, rows in display_rows.items():
        if len(rows) > 1:
            detail = ", ".join(f"R{row} ({rows[row]})" for row in sorted(rows))
            warnings.append(f"ROW y={y}: mixed sculpted rows {detail}. Separate by y and preserve rowNumber.")
    for field, mapping in (("keys", data["keys"]), ("keyTemplates", templates)):
        diff = ids ^ mapping.keys()
        if not playground:
            require(not diff, f"$.{field}: layout ID mismatch {sorted(diff)}")
        elif mapping.keys() - ids:
            warnings.append(f"$.{field}: IDs outside layout {sorted(mapping.keys() - ids)}")
    if playground and ids - data["keys"].keys():
        warnings.append(f"DEFAULT: {len(ids - data['keys'].keys())} keys rely on Playground styling")
    for uid, template in templates.items():
        require(string(template), f"$.keyTemplates.{uid}: expected template id")
    for uid, cap in data["keys"].items():
        path = f"$.keys.{uid}"
        check(cap, path, colorId=color, layers=lambda v: isinstance(v, list))
        for i, layer in enumerate(cap["layers"]):
            p = f"{path}.layers[{i}]"
            check(layer, p, colorId=color)
            for field, rule in (("id", string), ("x", number), ("y", number)):
                if not playground or field in layer:
                    require(rule(layer.get(field)), f"{p}.{field}: missing or invalid")
            if "id" in layer:
                lid = layer["id"]
                require(lid not in layers, f"{p}.id: duplicate {lid}")
                layers.add(lid)
            require(("textLabel" in layer) != ("vectDef" in layer), f"{p}: expected text or vector")
            if "textLabel" in layer:
                check(layer, p, textLabel=string, textSize=positive, textFontId=lambda v: type(v) is int)
            else:
                check(layer, p, vectDef=string, vectViewbox=viewbox, vectScale=positive)
    warnings.extend(print_review(data, material))
    warnings.extend(inspect_layers(data, colors, outlines, sizes, min_contrast))
    return warnings


def resolve_font(value, fonts):
    if type(value) is int and value > 0:
        return value
    require(string(value), "font: expected a name or positive export ID")
    matches = [f["id"] for f in fonts if f["name"].casefold() == value.strip().casefold()]
    require(len(matches) == 1, f"unknown or ambiguous font: {value}")
    return matches[0]


def replace_icon(cap, spec, icons, uid):
    check(spec, uid + ".icon", layer=string, collection=string, name=string)
    require(not set(spec) - {"layer", "collection", "name", "scale"}, f"{uid}: unknown icon option")
    target = next((l for l in cap["layers"] if l["id"] == spec["layer"]), None)
    require(target is not None, f"{uid}: unknown icon layer")
    group = icons.get(spec["collection"])
    require(isinstance(group, dict), f"{uid}: unknown icon collection, check --icons")
    vector = group.get(spec["name"])
    check(vector, uid + ".icon artwork", vectDef=string, vectViewbox=viewbox)
    scale = spec.get("scale", target.get("vectScale"))
    require(positive(scale), f"{uid}: provide a positive icon scale when replacing text")
    if "textLabel" in target:
        for field in ("textLabel", "textFontId", "textSize", "textAlign", "alignX"):
            target.pop(field, None)
    target.update(vectScale=scale, vectDef=vector["vectDef"], vectViewbox=vector["vectViewbox"])


def generate(data, recipe, icons_path=None, board_count=None):
    check(recipe, "recipe", name=string)
    material_name(recipe.get("material", "PBT"))
    require(not set(recipe) - {"name", "author", "language", "sublegends", "font", "palette", "overrides",
                               "novelties", "noveltyMode", "noveltyKeys", "noveltyArt",
                               "noveltyTheme", "noveltyDetail", "noveltyDetails", "noveltyLight",
                               "noveltyInk", "noveltyAccent", "material"}, "unknown recipe fields")
    data["name"] = recipe["name"]
    for field in ("author", "language"):
        if field in recipe:
            data[field] = recipe[field]
    if "sublegends" in recipe:
        data["layers"] = deepcopy(recipe["sublegends"])
    check_localization(data)
    palette = recipe.get("palette", {})
    overrides = recipe.get("overrides", {})
    require(isinstance(palette, dict) and isinstance(overrides, dict), "expected palette and overrides objects")
    missing = overrides.keys() - data["keys"].keys()
    require(not missing, f"unknown keys: {missing}")
    fonts = catalog("fonts") if "font" in recipe or any(
        isinstance(e, dict) and "font" in e for e in overrides.values()) else []
    default_font = resolve_font(recipe["font"], fonts) if "font" in recipe else None
    icons = None
    used = set()
    for uid, cap in data["keys"].items():
        for obj in [cap, *cap["layers"]]:
            old = obj["colorId"]
            used.add(old)
            obj["colorId"] = palette.get(old, old)
        edit = overrides.get(uid, {})
        require(isinstance(edit, dict) and not set(edit) - {"cap", "legend", "text", "layers", "font", "icon"},
                f"invalid override for {uid}")
        if "cap" in edit:
            cap["colorId"] = edit["cap"]
        if "layers" in edit:
            require(isinstance(edit["layers"], list), f"{uid}.layers: expected array")
            require(not ({"legend", "text", "font", "icon"} & edit.keys()), f"{uid}: layers conflicts with legend/text/font/icon")
            cap["layers"] = deepcopy(edit["layers"])
            continue
        if "legend" in edit:
            require(cap["layers"], f"{uid} has no legend")
            for layer in cap["layers"]:
                layer["colorId"] = edit["legend"]
        if "icon" in edit:
            if icons is None:
                icons = read(icons_path) if icons_path else catalog("icons")
                require(isinstance(icons, dict), "expected an icon collection map")
            replace_icon(cap, edit["icon"], icons, uid)
        texts = edit.get("text", {})
        targets = {l["id"]: l for l in cap["layers"] if "textLabel" in l}
        require(isinstance(texts, dict) and not texts.keys() - targets.keys(), f"unknown text layer for {uid}")
        font = default_font
        if "font" in edit:
            require(targets, f"{uid}: no text layers for font")
            font = resolve_font(edit["font"], fonts)
        if font is not None:
            for layer in targets.values():
                layer["textFontId"] = font
        for lid, value in texts.items():
            targets[lid]["textLabel"] = value
    require(not palette.keys() - used, f"unused palette sources: {palette.keys() - used}")
    if any(field.startswith("novelt") for field in recipe):
        apply_novelties(data, recipe, catalog("sizes"), color_map(), board_count)
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", action="version", version=f"YuzuForge {VERSION}")
    commands = parser.add_subparsers(dest="action", required=True)
    boards = commands.add_parser("boards", help="find local profiles and catalog candidates")
    boards.add_argument("query")
    case = commands.add_parser("case", help="suggest a palette from a case color")
    case.add_argument("hex")
    case.add_argument("--style", choices=STYLES, default="harmony")
    case.add_argument("--accent", help="hardware accent hex for accent style")
    swatches = commands.add_parser("swatches", help="find five close catalog colors by RGB distance")
    swatches.add_argument("hex", help="target RGB, e.g. C2CBB5")
    swatches.add_argument("--on", help="background color ID for contrast filtering")
    swatches.add_argument("--min-contrast", type=float, help="minimum contrast with --on (default 3)")
    deliver = commands.add_parser("deliver", help="separate selected artwork from a finished design")
    deliver.add_argument("file", type=Path)
    deliver.add_argument("output", type=Path)
    deliver.add_argument("--keys", nargs="+", required=True)
    deliver.add_argument("--delivery", choices=("assisted", "blank"), default="assisted")
    deliver.add_argument("--material", default="PBT")
    val = commands.add_parser("validate")
    val.add_argument("file", type=Path)
    val.add_argument("--covers", help="check the cap inventory against a preset or board export")
    val.add_argument("--playground", action="store_true", help="allow documented Playground defaults on import")
    val.add_argument("--same-layout", type=Path, help="compare IDs, labels, sizes, rows and positions")
    val.add_argument("--recolor-of", type=Path, help="allow only colors, name and author to change")
    gen = commands.add_parser("generate")
    gen.add_argument("--icons", type=Path, help="local vector collection JSON")
    gen.add_argument("recipe", type=Path)
    gen.add_argument("output", type=Path)
    source = gen.add_mutually_exclusive_group()
    source.add_argument("--base", type=Path)
    source.add_argument("--layout", choices=LAYOUTS, help="use a bundled ANSI layout or universal kit")
    val.add_argument("--layout", choices=LAYOUTS, help="verify against a bundled preset")
    for command in (val, gen):
        command.add_argument("--mode", choices=MODES, help="exact board or board with detached alternatives")
        command.add_argument("--min-contrast", type=float, default=3.0, help="preview threshold from 1 to 21 (default 3)")
        command.add_argument("--material", help="requested stock for print review (default PBT)")
        command.add_argument("--strict", action="store_true", help="fail on warnings before writing output")
        command.add_argument("--palette", action="store_true", help="show cap counts and layer contrast pairs")
    args = parser.parse_args()
    recipe = {}
    try:
        if args.action == "deliver":
            source = read(args.file)
            warnings = validate(source, material=args.material)
            design, files = prepare(source, args.keys, color_map(), args.delivery == "blank")
            warnings.extend(validate(design, material=args.material))
            same_layout(design, source)
            for warning in dict.fromkeys(warnings):
                print("WARN", warning)
            write_delivery(args.output, design, files)
            print(f"OK: {len(args.keys)} blank caps, {sum(k.endswith('.svg') for k in files)} SVGs")
            return
        if args.action == "boards":
            matches = search_boards(args.query, catalog("layouts"))
            print(f"{len(matches)} matches. Catalog entries have no key coordinates.")
            for line in matches[:8]:
                print(line)
            return
        if args.action == "case":
            colors = color_map()
            nearest, pairs = match_case(colors, args.hex, args.style, args.accent)
            print(f"Case estimate: {nearest} {colors[nearest]}")
            for role, (cap, ink, ratio) in pairs.items():
                print(f"{role}: {cap} {colors[cap]} with {ink} {colors[ink]} ({ratio:.2f}:1)")
            return
        if args.action == "swatches":
            require(args.on is not None or args.min_contrast is None, "--min-contrast requires --on")
            minimum = 3.0 if args.min_contrast is None else args.min_contrast
            for distance, cid, rgb, ratio in find_swatches(args.hex, color_map(), args.on, minimum):
                detail = f"  {ratio:.2f}:1 on {args.on}" if ratio is not None else ""
                print(f"{cid} {rgb}  RGB distance {distance:.1f}{detail}")
            return
        if args.action == "validate":
            data = read(args.file)
            require(args.layout or not args.mode, "validate --mode requires --layout")
        else:
            if args.layout or args.mode == "compatibility-kit":
                require(not args.base, "compatibility-kit needs a preset; use --layout instead of --base")
                data = preset_design(args.layout or "ansi-75", args.mode)
            else:
                data = read(args.base or ASSETS / "example.json")
            validate(data)
            count = len(data["layoutKeys"])
            if args.layout == "universal-kit":
                count = 108
            elif args.mode == "compatibility-kit":
                count -= len(spare_tokens(args.layout or "ansi-75"))
            recipe = read(args.recipe)
            generate(data, recipe, args.icons, count)
        playground = args.action == "validate" and args.playground
        material = material_name(args.material if args.material is not None else recipe.get("material", "PBT"))
        warnings = validate(data, args.min_contrast, playground=playground, material=material)
        print(f"Print review: {material}, dye-sub. Estimates only. Inspect curves, counters and fine gaps manually.")
        if args.action == "validate" and args.covers:
            target = preset_design(args.covers) if args.covers in LAYOUTS else read(Path(args.covers))
            validate(target, playground=True)
            profile = next(p for p in catalog("profiles") if p["id"] == target["keycapProfileId"])
            check_coverage(data, target, profile["isSculpted"])
            print(f"OK: inventory covers {len(target['layoutKeys'])} caps by label, size and profile")
        if args.action == "validate" and args.layout:
            same_layout(data, preset_design(args.layout, args.mode))
            print(f"OK: matching {args.layout} preset")
        if args.action == "validate" and args.same_layout:
            base = read(args.same_layout)
            validate(base, playground=playground)
            same_layout(data, base)
            print("OK: matching layout")
        if args.action == "validate" and args.recolor_of:
            base = read(args.recolor_of)
            validate(base, playground=playground)
            check_recolor(data, base)
            print("OK: recolor only")
        if args.palette:
            for line in palette_report(data, color_map()):
                print(line)
        for message in warnings:
            print("WARN", message)
        require(not args.strict or not warnings, f"strict validation failed with {len(warnings)} warnings")
        if args.action == "generate":
            payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")
            with args.output.open("xb") as out:
                out.write(payload + b"\n")
        print(f"OK: {len(data['layoutKeys'])} keys, {len(warnings)} warnings")
    except (ValueError, OSError, RecursionError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()
