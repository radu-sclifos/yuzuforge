"""Regression tests for density, artwork and spare placement."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/yuzuforge/scripts"))
import yuzu
from novelties import select


class NoveltyTests(unittest.TestCase):
    def test_density(self):
        for preset, counts in zip(yuzu.PRESETS, [(3, 7, 13), (3, 8, 15), (4, 10, 18),
                                                  (4, 10, 19), (5, 12, 22), (5, 13, 23),
                                                  (5, 13, 23), (5, 13, 23)]):
            board = yuzu.preset_design(preset)["layoutKeys"][:108]
            for level, count in zip(("none", "subtle", "balanced", "bold", 8), (0, *counts, 8)):
                with self.subTest(preset=preset, level=level):
                    self.assertEqual(len(select(board, level, [])), count)

    def test_delivery(self):
        for preset in yuzu.PRESETS:
            base = yuzu.preset_design(preset, "compatibility-kit")
            n = 108 if preset == "universal-kit" else len(yuzu.preset_design(preset)["keys"])
            chosen = select(base["layoutKeys"][:n], "bold", [])
            for mode in ("integrated", "both", "extras"):
                with self.subTest(preset=preset, mode=mode):
                    data = yuzu.generate(deepcopy(base), dict(name="Test", novelties="bold",
                                         noveltyMode=mode), board_count=n)
                    self.assertEqual(yuzu.validate(data), [])
                    count = len(base["keys"])
                    self.assertEqual(data["layoutKeys"][:count], base["layoutKeys"])
                    added = data["layoutKeys"][count:]
                    self.assertEqual(len(added), 0 if mode == "integrated" else len(chosen))
                    for key in base["layoutKeys"][n:]:
                        uid = key["id"]
                        self.assertEqual(data["keys"][uid], base["keys"][uid])
                    for key, spare in zip(chosen, added):
                        for field in ("rowNumber", "labelId", "sizeId"):
                            self.assertEqual(key[field], spare[field])
                        uid = key["id"]
                        standard = uid if mode == "extras" else spare["id"]
                        self.assertEqual(data["keys"][standard], base["keys"][uid])

    def test_invalid_requests(self):
        for options in [dict(novelties=v) for v in (-1, 82, True, "many", 1.2)] + [
                dict(noveltyKeys=["BGN001"] * 2), dict(noveltyKeys=["missing"]),
                dict(noveltyMode="invalid"), dict(noveltyArt={"BGN001": []}),
                dict(noveltyArt={"BGN002": []}), dict(noveltyInk="missing")]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                yuzu.generate(yuzu.catalog("example"), dict({"name": "Bad", "novelties": 1}, **options))

    def test_alpenglow(self):
        base = yuzu.catalog("example")
        recipe = yuzu.read(ROOT / "examples/alpenglow.recipe.json")
        data = yuzu.generate(deepcopy(base), recipe)
        yuzu.same_layout(data, base)
        self.assertEqual(yuzu.validate(data), [])
        self.assertEqual(data, yuzu.read(ROOT / "examples/alpenglow.json"))
        self.assertEqual(sum(any(l["id"].startswith("NV") for l in cap["layers"])
                             for cap in data["keys"].values()), 18)
        self.assertEqual(data["keys"]["BGN001"]["layers"][0]["vectScale"], 41)
        self.assertEqual(len(data["keys"]["BGN076"]["layers"]), 7)

    def test_graphic_defaults(self):
        data = yuzu.generate(yuzu.catalog("example"), {"name": "Subtle", "noveltyMode": "integrated"})
        self.assertEqual(len(data["keys"]), 81)
        self.assertEqual(sum(any(l["id"].startswith("NV") for l in cap["layers"])
                             for cap in data["keys"].values()), 4)
        kit = yuzu.read(ROOT / "examples/alpenglow-athena75.json")
        self.assertEqual(len(kit["keys"]), 98)
        for key in kit["layoutKeys"][80:]:
            layers = kit["keys"][key["id"]]["layers"]
            self.assertTrue(layers and all("vectDef" in layer for layer in layers))
            if key["labelId"] == "enter":
                self.assertEqual(len(layers), 1)
                self.assertEqual(layers[0]["vectViewbox"], "0 0 340 100")
                self.assertGreater(layers[0]["vectScale"], 45)
            elif key["labelId"] in ("shift", "space", "backspace"):
                self.assertGreater(len(layers), 1)

    def test_gallery_artwork(self):
        for name in ("laguna", "lido-76", "after-rain", "night-ferry-108"):
            with self.subTest(name=name):
                recipe = yuzu.read(ROOT / "examples" / (name + ".recipe.json"))
                design = yuzu.read(ROOT / "examples" / (name + ".json"))
                full = name == "night-ferry-108"
                base = yuzu.preset_design("ansi-108" if full else "ansi-75")
                yuzu.same_layout(design, base)
                self.assertEqual(recipe["material"], "PBT")
                self.assertEqual(yuzu.validate(design, 4.5, material=recipe["material"]), [])
                targets = set(recipe["noveltyKeys"])
                self.assertEqual(len(targets), 5 if full else 4)
                self.assertEqual(set(recipe["noveltyArt"]), targets)
                for uid in targets:
                    layers = design["keys"][uid]["layers"]
                    self.assertTrue(layers and all("vectDef" in layer for layer in layers))
                    design["keys"][uid]["layers"] = base["keys"][uid]["layers"]
                if name != "lido-76":
                    yuzu.check_recolor(design, base)
