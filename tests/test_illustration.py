"""Regression coverage for independent density and detail controls."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/yuzuforge/scripts"))
import yuzu
from illustration import DETAILS, THEMES


class IllustrationTests(unittest.TestCase):
    def test_invalid_source_layer_reports_key(self):
        for layer in (None, {}, {"colorId": []}, {"colorId": "missing"}):
            with self.subTest(layer=layer):
                recipe = dict(name="Invalid", novelties=1, overrides={"BGN001": {"layers": [layer]}})
                with self.assertRaisesRegex(ValueError, r"BGN001\.layers\[0\]\.colorId"):
                    yuzu.generate(yuzu.catalog("example"), recipe)

    def test_preset_matrix(self):
        for preset in yuzu.PRESETS:
            base = yuzu.preset_design(preset)
            for theme in THEMES:
                for detail in DETAILS:
                    with self.subTest(preset=preset, theme=theme, detail=detail):
                        recipe = dict(name="Test", noveltyTheme=theme, novelties="bold",
                                      noveltyDetail=detail)
                        data = yuzu.generate(deepcopy(base), recipe,
                                             board_count=108 if preset == "universal-kit" else None)
                        yuzu.same_layout(data, base)
                        self.assertEqual(yuzu.validate(data), [])

    def test_targeted_change(self):
        base = yuzu.catalog("example")
        r = dict(name="Trial", novelties="balanced", noveltyTheme="orbital")
        original = yuzu.generate(deepcopy(base), r)
        for detail in ("minimal", "illustrated", "experimental"):
            updated = yuzu.generate(deepcopy(base), dict(r, noveltyDetails={"BGN057": detail}))
            self.assertNotEqual(updated["keys"]["BGN057"], original["keys"]["BGN057"])
            updated["keys"]["BGN057"] = original["keys"]["BGN057"]
            self.assertEqual(updated, original)

    def test_bad_options(self):
        for fields in (dict(noveltyTheme="unknown"), dict(noveltyDetail=True),
                       dict(noveltyDetails={"BGN001": "extreme"}),
                       dict(noveltyDetails={"BGN002": "detailed"}),
                       dict(noveltyDetails={"BGN001": "minimal"}, noveltyArt={"BGN001": []}),
                       dict(noveltyLight="invalid")):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                yuzu.generate(yuzu.catalog("example"), dict(name="Bad", **fields))

    def test_orbita(self):
        base = yuzu.read(ROOT / "examples/athena75.base.json")
        recipe = yuzu.read(ROOT / "examples/orbita-80.recipe.json")
        design = yuzu.generate(deepcopy(base), recipe)
        self.assertEqual(design, yuzu.read(ROOT / "examples/orbita-80.json"))
        yuzu.same_layout(design, base)
        self.assertEqual(yuzu.validate(design, 4.5, material="PBT"), [])
        self.assertEqual(len(design["keys"]), 80)
        art = {uid: cap["layers"] for uid, cap in design["keys"].items()
               if any(l["id"].startswith("NV") for l in cap["layers"])}
        self.assertEqual(len(art), 10)
        self.assertTrue(all("vectDef" in l for layers in art.values() for l in layers))
        for uid in ("BGN028", "BGN057", "BGN076"):
            self.assertGreaterEqual(len(art[uid]), 4)
            self.assertEqual(len({l["colorId"] for l in art[uid]}), 3)
