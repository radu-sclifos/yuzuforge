"""Regression tests for the advanced vector toolkit and the Yuzu recipe boundary."""
import json
from math import pi
from pathlib import Path
import sys
import unittest

SKILL = Path(__file__).resolve().parents[1] / ".agents/skills/yuzuforge"
sys.path.insert(0, str(SKILL / "scripts"))
from illustration import vector
from vectors import box, combine, draw, ellipse, star
from vector_tools import along, difference, intersection, radial, ribbon, route, tile, union
import yuzu


def area(shape):
    total = 0
    for ring in shape.contours:
        points = [segment[-1] for segment in ring]
        total += sum(x*v-y*u for (x, y), (u, v) in zip(points, points[1:] + points[:1]))
    return total / 2


class ClippingTests(unittest.TestCase):
    def test_collinear_overlap_and_shared_edge(self):
        a = box(0, 0, 10, 10)
        for offset in (0, 4, 10, 12):
            b = box(offset, 0, 10, 10).reverse()
            overlap = max(0, 10-offset)*10
            self.assertEqual(area(union(a, b)), 200-overlap)
            self.assertEqual(area(intersection(a, b)), overlap)
            self.assertEqual(area(difference(a, b)), 100-overlap)
        self.assertEqual(len(union(a, box(10, 0, 10, 10)).contours), 1)

    def test_point_contact(self):
        a, b = box(0, 0, 5, 5), box(5, 5, 5, 5)
        self.assertEqual(len(union(a, b).contours), 2)
        empty = intersection(a, b)
        self.assertFalse(empty.contours)
        self.assertEqual(area(union(empty, a)), 25)
        with self.assertRaisesRegex(ValueError, "empty shape"):
            vector(9, empty, 6, "GR002")

    def test_holes_and_islands(self):
        a, b, c = box(0, 0, 10, 10), box(1, 1, 8, 8), box(3, 3, 4, 4)
        ring = difference(a, b)
        self.assertEqual(len(ring.contours), 2)
        self.assertEqual(area(ring), 36)
        self.assertEqual(area(union(ring, c)), 52)
        self.assertFalse(intersection(ring, c).contours)
        self.assertEqual(area(intersection(combine(a, b), c)), 16)
        self.assertEqual(area(intersection(combine(a, b.reverse()), c)), 0)

    def test_nonconvex_split(self):
        fork = draw((0, 0), (10, 0), (10, 10), (7, 10), (7, 3), (3, 3), (3, 10), (0, 10))
        pieces = intersection(fork, box(-5, 5, 20, 2))
        self.assertEqual(len(pieces.contours), 2)
        self.assertEqual(area(pieces), 12)

    def test_curves_and_tolerance(self):
        circle, half = ellipse(0, 0, 30), box(0, -40, 40, 80)
        coarse = intersection(circle, half, 1)
        fine = intersection(circle, half, 0.02)
        self.assertGreater(len(fine.path()), len(coarse.path()))
        self.assertAlmostEqual(area(fine), 450*pi, delta=1)
        self.assertAlmostEqual(area(fine), area(difference(circle, half, 0.02)), places=5)
        with self.assertRaises(ValueError):
            union(circle, half, 0)

    def test_export_grid(self):
        with self.assertRaisesRegex(ValueError, "degenerate"):
            difference(box(0, 0, 1, 1), box(0, 0, 0.00001, 1))

    def test_rotated_crossings(self):
        a = star(50, 50, 42, 18, 7).transform(angle=21)
        b = box(12, 12, 76, 35).transform(angle=40, pivot=(50, 50))
        overlap = area(intersection(a, b))
        self.assertAlmostEqual(area(union(a, b)) + overlap, area(a) + area(b), delta=0.02)
        self.assertAlmostEqual(area(difference(a, b)) + overlap, area(a), delta=0.02)


class PatternTests(unittest.TestCase):
    def test_distance_and_tangent(self):
        marker = draw((0, 0), (2, 0), (0, 1))
        points = route((0, 0), (2, 0), (2, 8))
        shape = along(marker, points, 3)
        self.assertEqual(shape.path(), "M0 0L2 0L0 1ZM2 3L2 5L1 3ZM2 8L2 10L1 8Z")
        self.assertEqual(along(marker, points, 1, orient=False).path(), "M2 3L4 3L2 4Z")

    def test_taper(self):
        self.assertEqual(area(ribbon(route((0, 0), (20, 0)), 4, 8)), 120)
        self.assertEqual(area(ribbon([(0, 0), (10, 0), (20, 0)], lambda t: 4+8*t)), 160)
        with self.assertRaisesRegex(ValueError, "sharp"):
            ribbon([(0, 0), (10, 0), (0, 0)], 2)
        with self.assertRaises(ValueError):
            ribbon([(0, 0), (10, 0)], 1, -2)

    def test_curved_route(self):
        points = route((0, 0), (10, 10, 20, 0), (30, -10, 40, 0, 50, 0))
        self.assertIn((10, 5), points)
        self.assertEqual(points[-1], (50, 0))
        self.assertGreater(area(ribbon(points, 2)), 100)
        with self.assertRaises(ValueError):
            route((0, 0), (0, 0))

    def test_sector_and_tile(self):
        seed = box(55, 10, 3, 5)
        petals = radial(seed, 6, reflect=True)
        self.assertEqual(len(petals.contours), 12)
        self.assertAlmostEqual(area(petals), 180)
        grid = tile(lambda i, j: box(0, 0, i+1, 2), 3, 2, 10, 10, stagger=5, alternate=True)
        self.assertEqual(area(grid), 24)
        self.assertEqual(grid.contours[3][0][0], (5, 12))
        with self.assertRaises(ValueError):
            radial(seed, 0)

    def test_layer_round_trip(self):
        moon = difference(ellipse(49, 50, 42), ellipse(68, 34, 36))
        tail = ribbon(route((93, 73), (150, 73, 185, 15, 284, 28)), 11, 5)
        lights = along(star(0, 0, 10, 5, 4), route((105, 44), (155, 12, 208, 12)), 4, orient=False)
        scene = combine(moon, tail, lights)
        layer = vector(2.25*19.05/2+0.1, scene, 9, "GR002", span=300)
        recipe = dict(name="Moonwake", material="PBT", novelties=1, noveltyKeys=["BGN057"],
                      noveltyArt={"BGN057": [layer]}, overrides={"BGN057": {"cap": "BL023"}})
        board = yuzu.generate(yuzu.preset_design("ansi-75"), json.loads(json.dumps(recipe)))
        self.assertEqual(yuzu.validate(board), [])
        self.assertEqual(board["keys"]["BGN057"]["layers"][0]["vectDef"], scene.path())
