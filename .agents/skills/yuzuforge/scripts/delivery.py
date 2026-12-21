"""Prepare selected caps for manual artwork placement in Playground."""
from copy import deepcopy
from pathlib import Path
import json
import os
import re
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile


def svg_layer(layer, color):
    if len(layer["vectDef"]) > 100_000:
        raise ValueError(f"{layer['id']}: SVG path exceeds 100,000 characters. "
                         "Simplify the drawing or split it into layers and review the result.")
    height = layer["vectScale"] * 0.1905
    _, _, width, view_height = map(float, layer["vectViewbox"].replace(",", " ").split())
    root = ElementTree.Element("svg", xmlns="http://www.w3.org/2000/svg",
                               viewBox=layer["vectViewbox"],
                               width=f"{height * width / view_height:.3f}mm",
                               height=f"{height:.3f}mm")
    ElementTree.SubElement(root, "path", d=layer["vectDef"], fill=color)
    return ElementTree.tostring(root, encoding="utf-8")


def prepare(design, targets, colors, blank=False):
    layout = {key["id"]: key for key in design["layoutKeys"]}
    if not targets or len(set(targets)) != len(targets):
        raise ValueError("Select each target key exactly once")
    result = deepcopy(design)
    files = {}
    guide = [
        "# Artwork placement", "",
        "Import design.json via Export/Import JSON. Locate each cap by its top-left layout "
        "coordinates in key units. Add layers in the order listed, bottom first. For each SVG "
        "choose Add image and Upload from disk. Set the ink and Size in Playground. "
        "Upload first, then adjust the layer. The editor may reset Size to 30 and keep its "
        "current ink. Use Add text for lettering. X is measured from the left edge in mm, Y from the "
        "vertical center in mm. Check alignment and margins before saving.", "",
    ]
    for index, uid in enumerate(targets, 1):
        if uid not in layout:
            raise ValueError(f"Unknown key {uid}")
        key = layout[uid]
        cap = result["keys"][uid]
        layers = cap["layers"]
        cap["layers"] = []
        if blank:
            continue
        if not layers:
            raise ValueError(f"{uid}: no artwork to export")
        title = f"R{key['rowNumber']}-{key['labelId']}-{key['sizeId']}-{uid}"
        stem = re.sub(r"[^a-zA-Z0-9._-]", "-", title)[:100]
        lines = sorted({item["y"] for item in layout.values()})
        line = lines.index(key["y"]) + 1
        column = 1 + sum(item["y"] == key["y"] and item["x"] < key["x"]
                         for item in layout.values())
        guide.extend([f"## {index}. {stem}", "",
                      f"Line {line} from top, key {column} from left · "
                      f"position ({key['x']}, {key['y']}) · cap {cap['colorId']}", ""])
        for number, layer in enumerate(layers, 1):
            if layer.get("lockX") != "left" or layer.get("lockY") or layer.get("rotation"):
                raise ValueError(f"{uid}: use unrotated layers with a left lock")
            ink = layer["colorId"]
            if "vectDef" in layer:
                filename = f"artwork/{index:03}-{stem}-{number:02}.svg"
                files[filename] = svg_layer(layer, colors[ink])
                description = f"`{filename}` · Size {layer['vectScale']}"
            elif "textLabel" in layer:
                description = (f"Text {layer['textLabel']!r} · font {layer['textFontId']} "
                               f"· size {layer['textSize']} · align {layer.get('textAlign', 'center')}")
            else:
                raise ValueError(f"{uid}: expected explicit vector or text artwork")
            guide.append(f"{number}. {description} · {ink} · X {layer['x']} "
                         f"· Y {layer['y']} · anchor {layer.get('alignX', 'center')}")
        guide.append("")
    if not blank:
        files["artwork-guide.md"] = "\n".join(guide).encode("utf-8")
    return result, files


def write_delivery(output, design, files):
    payload = (json.dumps(design, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    suffix = ".zip" if files else ".json"
    if output.suffix.lower() != suffix:
        raise ValueError(f"Expected a {suffix} output")
    with TemporaryDirectory(dir=output.parent) as temp:
        staged = Path(temp) / output.name
        if files:
            contents = {"design.json": payload, **files}
            with ZipFile(staged, "x", ZIP_DEFLATED) as archive:
                for name, data in contents.items():
                    archive.writestr(name, data)
            with ZipFile(staged) as archive:
                for name, data in contents.items():
                    if archive.read(name) != data:
                        raise ValueError(f"Archive mismatch for {name}")
        else:
            staged.write_bytes(payload)
        # Publish only a complete file, without replacing an earlier delivery.
        if os.name == "nt":
            staged.rename(output)
        else:
            os.link(staged, output)
