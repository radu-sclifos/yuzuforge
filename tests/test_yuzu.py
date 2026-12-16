import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/yuzuforge/scripts"))
import yuzu


class YuzuTests(unittest.TestCase):
    def setUp(self):
        self.base = yuzu.catalog("example")

    def test_example(self):
        self.assertEqual(yuzu.validate(self.base), [])

    def test_generated(self):
        original = copy.deepcopy(self.base)
        design = yuzu.generate(self.base, yuzu.read(ROOT / "examples/laguna.recipe.json"))
        self.assertEqual(design, yuzu.read(ROOT / "examples/laguna.json"))
        self.assertEqual(yuzu.validate(design), [])
        self.assertEqual(design["layoutKeys"], original["layoutKeys"])
        self.assertEqual(design["keyTemplates"], original["keyTemplates"])
        self.assertIn("vectDef", design["keys"]["BGN001"]["layers"][0])
        self.assertEqual(design["keys"]["BGN002"]["layers"][0]["colorId"], "BL013")
        for uid, cap in original["keys"].items():
            if uid in {"BGN001", "BGN028", "BGN057", "BGN076"}:
                continue
            self.assertEqual([l.get("vectDef") for l in cap["layers"]],
                             [l.get("vectDef") for l in design["keys"][uid]["layers"]])

    def test_invalid(self):
        for error, mutate in [
            ("colorId", lambda d: d["keys"]["BGN001"].update(colorId="BAD")),
            ("duplicate", lambda d: d["layoutKeys"][1].update(id="BGN001")),
            ("overlap", lambda d: d["layoutKeys"][1].update(x=0)),
            ("keyTemplates", lambda d: d["keyTemplates"].pop("BGN001")),
            ("sizeId", lambda d: d["layoutKeys"][0].update(sizeId="bad")),
            ("labelId", lambda d: d["layoutKeys"][0].update(labelId="bad")),
            ("textSize", lambda d: d["keys"]["BGN001"]["layers"][0].update(textSize=-1)),
        ]:
            with self.subTest(error=error):
                data = copy.deepcopy(self.base)
                mutate(data)
                with self.assertRaisesRegex(ValueError, error):
                    yuzu.validate(data)

    def test_unknown_override(self):
        with self.assertRaisesRegex(ValueError, "unknown keys"):
            yuzu.generate(self.base, {"name": "test", "overrides": {"esc": {}}})

    def test_warning(self):
        self.base["keys"]["BGN001"]["colorId"] = "GR001"
        self.assertIn("same color", yuzu.validate(self.base)[0])

    def test_duplicate_json(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            yuzu.unique([("x", 1), ("x", 2)])

    def test_lido(self):
        target = yuzu.catalog("lido-76")
        recipe = yuzu.read(ROOT / "examples/lido-76.recipe.json")
        actual = yuzu.generate(copy.deepcopy(self.base), recipe)
        yuzu.same_layout(actual, target)
        for uid, cap in target["keys"].items():
            if uid not in recipe["noveltyKeys"]:
                self.assertEqual(actual["keys"][uid], cap)
        self.assertEqual(actual, yuzu.read(ROOT / "examples/lido-76.json"))
        self.assertEqual(yuzu.validate(actual), [])
        yuzu.same_layout(actual, self.base)

    def test_layout(self):
        design = copy.deepcopy(self.base)
        design["layoutKeys"].reverse()
        yuzu.same_layout(design, self.base)
        design["layoutKeys"][-1]["x"] += 0.1
        with self.assertRaisesRegex(ValueError, "BGN001.x"):
            yuzu.same_layout(design, self.base)

    def test_bad_viewbox(self):
        for value in ("0 0 1", "0 0 1 -2", "0 0 nan 1", "0 0 0 2"):
            data = yuzu.catalog("lido-76")
            data["keys"]["BGN001"]["layers"][0]["vectViewbox"] = value
            with self.assertRaisesRegex(ValueError, "vectViewbox"):
                yuzu.validate(data)

    def test_blank_and_conflict(self):
        recipe = {"name": "Blank", "overrides": {"BGN001": {"layers": []}}}
        data = yuzu.generate(self.base, recipe)
        self.assertEqual(data["keys"]["BGN001"]["layers"], [])
        recipe["overrides"]["BGN001"]["legend"] = "GR002"
        with self.assertRaisesRegex(ValueError, "conflicts"):
            yuzu.generate(data, recipe)

    def test_design_example(self):
        guide = (yuzu.ASSETS.parent / "design.md").read_text("utf8")
        import json
        recipe = json.loads(guide.split("```json")[1].split("```")[0])
        self.assertEqual(yuzu.validate(yuzu.generate(self.base, recipe)), [])
