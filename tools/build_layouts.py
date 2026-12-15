"""Rebuild the standalone YuzuForge presets from the bundled catalogs."""
import json
from pathlib import Path
import sys

SKILL = Path(__file__).resolve().parents[1] / ".agents/skills/yuzuforge"
sys.path.insert(0, str(SKILL / "scripts"))
import yuzu
from compatibility import arrange_spares


def build():
    design = yuzu.catalog("example")
    templates = design["keyTemplates"]
    arrows = {k["labelId"]: design["keys"][k["id"]]["layers"][0]
              for k in design["layoutKeys"] if k["labelId"].startswith("arrow-")}
    # Reuse the observed modifier, letter/space and two-symbol templates.
    mod, alpha, dual = (templates[k] for k in ("BGN001", "BGN031", "BGN015"))
    symbols = {k["labelId"]: [layer["textLabel"] for layer in design["keys"][k["id"]]["layers"]]
               for k in design["layoutKeys"] if templates[k["id"]] == dual}
    symbols.update({"iso-backslash": ["\\", "|"], "iso-hash": ["#", "~"]})
    labels = {item["labelId"]: item["content"] for item in yuzu.catalog("labels")}
    sizes = yuzu.catalog("sizes")
    names = {"print": "PrtSc", "scroll": "ScrLk", "break": "Pause", "numpad-lock": "Num",
             "page-up": "PgUp", "page-down": "PgDn", "super": "Win", "iso-enter": "Enter",
             "enter": "Enter"}
    design.update(layoutKeys=[], keys={}, keyTemplates={})

    prefix = "YF"

    def strip(x, y, row, spec):
        for token in spec.split():
            label, _, size = token.partition(":")
            size = size or "1u"
            uid = f"{prefix}{len(design['layoutKeys']) + 1:03}"
            design["layoutKeys"].append(dict(id=uid, labelId=label, sizeId=size,
                                             rowNumber=row, x=x, y=y))
            letter = len(label) == 1 and label.isalpha()
            digit = label.startswith("numpad-") and label[-1].isdigit()
            primary = letter or digit or label in symbols or label in ("space", "numpad-dot")
            design["keyTemplates"][uid] = dual if label in symbols else alpha if primary else mod
            bg, fg = ("GR002", "GR001") if primary else ("GR001", "GR002")
            layers = []
            design["keys"][uid] = dict(colorId=bg, layers=layers)
            width = sizes[size]["width"]
            center = round(19.05 * width / 2 + 0.1, 3)
            if size == "1.75us":
                center = 11.87
            if label == "iso-enter":
                center = 16.7
            texts = symbols.get(label, [names[label]] if label in names else labels[label])
            if label in arrows:
                layers.append(dict(arrows[label], id=f"{uid}L0", colorId=fg))
                texts = []
            for i, text in enumerate(texts):
                if len(texts) == 2:
                    offset, font_size = ((1.0, 4.7), (-4.55, 3.65))[i]
                else:
                    offset = -1.35
                    font_size = 5.3 if primary else min(3.5, 16 * width / max(1, len(text)))
                layers.append(dict(id=f"{uid}L{i}", x=center, y=offset, lockX="left", colorId=fg,
                                   textFontId=26, textLabel=text, textSize=round(font_size, 2)))
            x += width

    # Main block, navigation cluster, and numpad. Keep IDs stable across presets.
    strip(0, 0, 1, "esc")
    strip(2, 0, 1, "f1 f2 f3 f4")
    strip(6.5, 0, 1, "f5 f6 f7 f8")
    strip(11, 0, 1, "f9 f10 f11 f12")
    strip(15.25, 0, 1, "print scroll break")
    strip(0, 1.5, 1, "tilde 1 2 3 4 5 6 7 8 9 0 dash equal backspace:2u")
    strip(15.25, 1.5, 1, "ins home page-up")
    strip(18.5, 1.5, 1, "numpad-lock numpad-slash numpad-star numpad-dash")
    strip(0, 2.5, 2, "tab:1.5u Q W E R T Y U I O P bracket-left bracket-right backslash:1.5u")
    strip(15.25, 2.5, 2, "del end page-down")
    strip(18.5, 2.5, 2, "numpad-7 numpad-8 numpad-9 numpad-plus:2uv")
    strip(0, 3.5, 3, "caps-lock:1.75u A S D F:1uh G H J:1uh K L semicolon apostrophe enter:2.25u")
    strip(18.5, 3.5, 3, "numpad-4 numpad-5:1uh numpad-6")
    strip(0, 4.5, 4, "shift:2.25u Z X C V B N M comma dot slash shift:2.75u")
    strip(16.25, 4.5, 4, "arrow-up")
    strip(18.5, 4.5, 4, "numpad-1 numpad-2 numpad-3 numpad-enter:2uv")
    strip(0, 5.5, 4, "ctrl:1.25u super:1.25u alt:1.25u space:6.25ux alt:1.25u super:1.25u menu:1.25u ctrl:1.25u")
    strip(15.25, 5.5, 4, "arrow-left arrow-down arrow-right")
    strip(18.5, 5.5, 4, "numpad-0:2u numpad-dot")

    def snapshot(name, count):
        design["name"] = name
        warnings = yuzu.validate(design)
        if warnings or len(design["layoutKeys"]) != count:
            raise ValueError(f"{name}: {len(design['layoutKeys'])} keys, {warnings}")
        return json.dumps(design, indent=2, ensure_ascii=False) + "\n"

    presets = {"ansi-104": snapshot("ANSI 104", 104)}
    strip(18.5, 0, 1, "m1 m2 m3 m4")
    presets["ansi-108"] = snapshot("ANSI 108", 108)

    # Detached alternatives. Each cap retains its intended sculpted row.
    strip(0, 0, 2, "iso-enter:enter")
    strip(0, 0, 3, "iso-hash caps-lock:1.75us page-down")
    strip(0, 0, 4, "shift:1.25u iso-backslash altgr:1.25u shift:1.75u shift:2u shift")
    strip(0, 0, 1, "f13 del home")
    strip(0, 0, 4, "end numpad-0")
    strip(0, 0, 2, "numpad-plus")
    strip(0, 0, 4, "cmd:1.25u opt:1.25u opt:1.25u cmd:1.25u fn:1.25u")
    strip(0, 0, 4, "ctrl alt super fn")
    strip(0, 0, 4, "ctrl:1.5u super alt:1.5u alt:1.5u ctrl:1.5u")
    strip(0, 0, 4, "space:7ux space:6ux space:2.25ux space:2.75ux space:1ux space:2ux")
    arrange_spares(design["layoutKeys"], 108, sizes)
    presets["universal-kit"] = snapshot("Universal Kit 144", 144)
    # The TKL keeps the full-size IDs for every key outside the numpad.
    design = json.loads(presets["ansi-104"])
    for key in list(design["layoutKeys"]):
        if key["labelId"].startswith("numpad-"):
            design["layoutKeys"].remove(key)
            del design["keys"][key["id"]]
            del design["keyTemplates"][key["id"]]
    presets["ansi-tkl"] = snapshot("ANSI TKL", 87)

    # Preserve the exact 81-key export, including original IDs and artwork.
    design = yuzu.catalog("example")
    presets["ansi-75"] = snapshot("ANSI 75%", 81)

    for percent, count in ((60, 61), (65, 68), (96, 100)):
        prefix = f"C{percent}"
        design.update(layoutKeys=[], keys={}, keyTemplates={})
        y = 1.25 if percent == 96 else 0
        if percent == 96:
            strip(0, 0, 1, "esc f1 f2 f3 f4 f5 f6 f7 f8 f9 f10 f11 f12 del home end page-up page-down ins")
        first = "tilde" if percent == 96 else "esc"
        strip(0, y, 1, first + " 1 2 3 4 5 6 7 8 9 0 dash equal backspace:2u")
        strip(0, y + 1, 2, "tab:1.5u Q W E R T Y U I O P bracket-left bracket-right backslash:1.5u")
        strip(0, y + 2, 3, "caps-lock:1.75u A S D F:1uh G H J:1uh K L semicolon apostrophe enter:2.25u")
        right = "shift:2.75u" if percent == 60 else "shift:1.75u arrow-up"
        strip(0, y + 3, 4, "shift:2.25u Z X C V B N M comma dot slash " + right)
        right = "alt:1.25u super:1.25u fn:1.25u ctrl:1.25u" if percent == 60 else "alt fn ctrl arrow-left arrow-down arrow-right"
        strip(0, y + 4, 4, "ctrl:1.25u super:1.25u alt:1.25u space:6.25ux " + right)
        if percent == 65:
            for index, label in enumerate(("del", "page-up", "page-down", "end")):
                strip(15, index, index + 1, label)
        if percent == 96:
            strip(15, y, 1, "numpad-lock numpad-slash numpad-star numpad-dash")
            strip(15, y + 1, 2, "numpad-7 numpad-8 numpad-9 numpad-plus:2uv")
            strip(15, y + 2, 3, "numpad-4 numpad-5:1uh numpad-6")
            strip(15, y + 3, 4, "numpad-1 numpad-2 numpad-3 numpad-enter:2uv")
            strip(16, y + 4, 4, "numpad-0 numpad-dot")
        presets[f"ansi-{percent}"] = snapshot(f"ANSI {percent}%", count)
    return presets


if __name__ == "__main__":
    directory = yuzu.ASSETS / "layouts"
    directory.mkdir(exist_ok=True)
    for slug, payload in build().items():
        (directory / f"{slug}.json").write_text(payload, encoding="utf-8")
