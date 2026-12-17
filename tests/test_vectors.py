"""Check drawing geometry and the recipe boundary without rendering images."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/yuzuforge"
sys.path.insert(0, str(SKILL / "scripts"))
from illustration import vector
from novelties import needle
from vectors import box, cloud, combine, draw, ellipse, heart, star
import yuzu


class VectorTests(unittest.TestCase):
    def test_control_points_and_reverse(self):
        shape = draw((0, 0), (1, 2), (3, 4, 5, 6), (7, 8, 9, 10, 11, 12))
        self.assertEqual(shape.path(), "M0 0L1 2Q3 4 5 6C7 8 9 10 11 12Z")
        self.assertEqual(shape.reverse().path(), "M11 12C9 10 7 8 5 6Q3 4 1 2L0 0Z")
        self.assertEqual(shape.reverse().reverse(), shape)
        self.assertEqual(shape.transform(scale=2, dx=3, dy=-1).path(),
                         "M3 -1L5 3Q9 7 13 11C17 15 21 19 25 23Z")

    def test_transform_order(self):
        triangle = draw((2, 1), (3, 1), (2, 2))
        copy = triangle.transform(pivot=(1, 1), mirror=True, scale=2, angle=90, dx=5, dy=5)
        self.assertEqual(copy.path(), "M6 4L6 2L4 4Z")
        self.assertEqual(triangle.path(), "M2 1L3 1L2 2Z")

    def test_preserve_arrows(self):
        for direction, path in zip(("up", "right", "down", "left"), (
                "M50 0L93 91L50 69L7 91Z", "M100 50L9 93L31 50L9 7Z",
                "M50 100L7 9L50 31L93 9Z", "M0 50L91 7L69 50L91 93Z")):
            self.assertEqual(needle(direction), path)

    def test_compound(self):
        frame = combine(box(0, 0, 100, 100), box(10, 10, 80, 80).reverse())
        self.assertEqual(frame.path(), "M0 0L100 0L100 100L0 100ZM10 90L90 90L90 10L10 10Z")
        self.assertEqual(frame.transform(angle=360).path(), frame.path())

    def test_reject_invalid_geometry(self):
        for call in (lambda: draw((0, 0), (2, 3, 4)), lambda: ellipse(0, 0, 0),
                     lambda: box(0, 0, 10, 20, 6), lambda: star(0, 0, 4, 6),
                     lambda: heart().transform(dx=float("nan")), combine):
            with self.assertRaises(ValueError):
                call()

    def test_recipe_round_trip(self):
        shapes = [ellipse(50, 50, 32, 24), box(10, 10, 80, 80, 12), star(50, 50, 45, 22),
                  heart(), cloud()]
        for shape in shapes:
            layer = vector(9.625, shape, 7, "GR001")
            self.assertEqual(layer, vector(9.625, shape.path(), 7, "GR001"))
            recipe = dict(name="Test", novelties=1, noveltyKeys=["BGN001"], noveltyMode="extras",
                          noveltyArt={"BGN001": [layer]})
            board = yuzu.generate(yuzu.preset_design("ansi-75"), json.loads(json.dumps(recipe)))
            self.assertEqual(board["keys"]["NV001"]["layers"][0]["vectDef"], shape.path())
            self.assertEqual(yuzu.validate(board), [])
