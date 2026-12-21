"""Native curve and image-assisted workflow regression checks."""
import importlib.util
import json
import re
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zlib

SKILL = Path(__file__).resolve().parents[1] / ".agents/skills/yuzuforge"
sys.path.insert(0, str(SKILL / "scripts"))
from illustration import vector
from organic import silhouette, stroke
from trace_art import SpriteSheet, trace_ink, trace_png
import yuzu


def png(rows, channels=4, depth=8, filtered=False):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))

    header = struct.pack(">IIBBBBB", len(rows[0]), len(rows), depth, 6 if channels == 4 else 2, 0, 0, 0)
    data = b"".join(b"\x00" + b"".join(bytes(p[:channels]) for p in row) for row in rows)
    if filtered:
        # Filtered representation of five identical, opaque white RGBA rows.
        first = bytes([255]*4)
        data = (b"\x00" + first*5 + b"\x01" + first + bytes(16)
                + b"\x02" + bytes(20) + b"\x03" + bytes([128]*4) + bytes(16)
                + b"\x04" + bytes(20))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(data)) + chunk(b"IEND", b""))


class InkTests(unittest.TestCase):
    def test_alpha_mask_preserves_hole_and_scale(self):
        transparent = (0, 0, 0, 0)
        ink = (210, 80, 60, 255)
        rows = [[ink if 3 <= max(abs(x-10), abs(y-10)) <= 8 else transparent
                 for x in range(21)] for y in range(21)]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ring.png"
            path.write_bytes(png(rows))
            layers, removed = trace_ink(path, "PK003", 9.625, 9)
            self.assertFalse(removed)
            self.assertEqual(layers[0]["vectDef"].count("M"), 2)
            self.assertEqual(layers[0]["vectViewbox"], "0 0 1000 1000")
            self.assertAlmostEqual(layers[0]["vectScale"] * .1905, 9, places=3)
            path.write_bytes(png([[ink]*10]*10))
            with self.assertRaisesRegex(ValueError, "Opaque"):
                trace_ink(path, "PK003", 9.625, 9)


class GestureTests(unittest.TestCase):
    def test_interpolation_and_seam(self):
        points = [(1, 1), (12, 4), (70, 29), (36, 90), (5, 65)]
        shape = silhouette(points)
        ring = shape.contours[0]
        self.assertEqual([seg[-1] for seg in ring], points + points[:1])
        self.assertEqual(shape, silhouette(points + points[:1]))
        self.assertEqual(shape.path().count("C"), len(points))
        for i, p in enumerate(points):
            incoming = ring[i or -1][-2]
            outgoing = ring[i+1][0]
            a, b = p[0]-incoming[0], p[1]-incoming[1]
            c, d = outgoing[0]-p[0], outgoing[1]-p[1]
            self.assertAlmostEqual(a*d-b*c, 0)
            self.assertGreater(a*c+b*d, 0)

    def test_corner_control(self):
        ring = silhouette([(0, 0), (10, 0), (10, 10), (0, 10)], corners=[1]).contours[0]
        self.assertEqual(ring[1][1][1], 0)
        self.assertEqual(ring[2][0][0], 10)

    def test_pressure_caps_and_flat_ends(self):
        pts = [(10, 20), (40, 20), (70, 20)]
        shape = stroke(pts, [4, 12, 8])
        ring = shape.contours[0]
        self.assertEqual(ring[0][0], (10, 18))
        self.assertEqual(ring[1][-1], (40, 14))
        self.assertEqual(ring[3][-1], (74, 20))
        self.assertEqual(ring[-1][-1], ring[0][0])
        self.assertEqual(stroke(pts, 5, rounded=False).path().count("C"), 4)

    def test_invalid_gestures(self):
        for fn in (lambda: silhouette([(0, 0), (0, 1)]),
                   lambda: stroke([(0, 0), (0, 0)], 2),
                   lambda: stroke([(0, 0), (1, 2)], [2]),
                   lambda: stroke([(0, 0), (1, 2)], -1),
                   lambda: stroke([(0, 0), (1, 2), (0, 0)], 2),
                   lambda: stroke([(0, 0), (1, 2)], 3, smooth=2)):
            with self.assertRaises(ValueError):
                fn()

    def test_native_curve_round_trip(self):
        leaf = silhouette([(9, 78), (17, 44), (39, 27), (73, 21), (93, 10),
                           (84, 48), (57, 78), (25, 82)], corners=(0, 4))
        layer = vector(9.625, leaf, 9, "GR002")
        cap = generate([layer])
        self.assertEqual(cap["layers"][0]["vectDef"], leaf.path())


def generate(layers):
    recipe = dict(name="Test", material="PBT", novelties=1, noveltyKeys=["BGN001"],
                  noveltyArt={"BGN001": layers}, overrides={"BGN001": {"cap": "BL023"}})
    board = yuzu.generate(yuzu.preset_design("ansi-75"), json.loads(json.dumps(recipe)))
    warnings = yuzu.validate(board)
    if warnings:
        raise AssertionError(warnings)
    return board["keys"]["BGN001"]


class TraceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "source.png"
        self.clear = (0, 255, 0, 0)
        self.ink = (250, 249, 249, 255)
        self.sky = (150, 200, 250, 255)
        self.palette = {"ffffff": "GR002", "96c8fa": "BL002"}

    def trace(self, **options):
        return trace_png(self.path, self.palette, 9.625, 8, **options)

    def test_backend_options(self):
        self.path.write_bytes(png([[self.ink]*8 for _ in range(8)]))
        with self.assertRaisesRegex(ValueError, "backend"):
            self.trace(backend="unknown")
        with self.assertRaisesRegex(ValueError, "built-in"):
            self.trace(backend="vtracer", smooth=0.5)

    def test_curves_smooth_both_sides_of_an_outline(self):
        rows = [[self.ink if 25 < (x-20)**2+(y-20)**2 < 225 else self.clear
                 for x in range(40)] for y in range(40)]
        rows[2][2] = self.sky
        self.path.write_bytes(png(rows))
        layers, removed = self.trace(backend="curves")
        self.assertEqual(removed, {"BL002": 1})
        sheet = SpriteSheet(self.path, 1, 1)
        self.assertEqual(sheet.trace(sheet.cell(0, 0), self.palette, 9.625, 8,
                                     backend="curves"), (layers, removed))
        path = generate(layers)["layers"][0]["vectDef"]
        self.assertEqual(path.count("Z"), 2)
        areas = []
        for ring in path.split("Z")[:-1]:
            self.assertRegex(ring, r"^M[\d. ]+(C[\d. ]+)+$")
            coords = list(map(float, re.findall(r"[\d.]+", ring)))
            pts = [complex(x, y) for x, y in zip(coords[::2], coords[1::2])]
            self.assertEqual(pts[0], pts[-1])
            anchors = pts[::3]
            areas.append(sum((a.conjugate()*b).imag for a, b in zip(anchors, anchors[1:])))
            # Match both tangents at each join, including the wraparound seam.
            pts.pop()
            for i in range(0, len(pts), 3):
                self.assertLess(abs(2*pts[i]-pts[i-1]-pts[i+1]), 0.0004)
        self.assertLess(areas[0]*areas[1], 0)

    @unittest.skipUnless(importlib.util.find_spec("vtracer"), "optional VTracer")
    def test_vtracer_registered_inks(self):
        rows = [[self.ink if 36 < (x-20)**2+(y-20)**2 < 225 else
                 self.sky if 42 <= x < 56 and 10 <= y < 30 else self.clear
                 for x in range(60)] for y in range(40)]
        rows[2][2] = self.sky
        self.path.write_bytes(png(rows))
        layers, removed = trace_png(self.path, self.palette, 9.625, 6, backend="vtracer")
        self.assertEqual(removed, {"BL002": 1})
        self.assertEqual([l["colorId"] for l in layers], ["GR002", "BL002"])
        self.assertEqual([l["vectDef"].count("M") for l in layers], [2, 1])
        for layer in layers:
            self.assertEqual(layer["vectViewbox"], "0 0 60 40")
            self.assertIn("C", layer["vectDef"])
            self.assertNotIn("<", layer["vectDef"])
        sheet = SpriteSheet(self.path, 1, 1)
        self.assertEqual(sheet.trace(sheet.cell(0, 0), self.palette, 9.625, 6,
                                     backend="vtracer"), (layers, removed))
        # The validator treats shared curve frames as overlapping rectangles.
        for layer in layers:
            self.assertEqual(generate([layer])["layers"][0]["vectDef"], layer["vectDef"])

    def test_hole_and_transparency(self):
        rows = [[self.ink if 1 <= x <= 8 and 1 <= y <= 8 and not (3 <= x <= 6 and 3 <= y <= 6)
                 else self.clear for x in range(10)] for y in range(10)]
        self.path.write_bytes(png(rows))
        layers, removed = self.trace()
        self.assertEqual(removed, {})
        self.assertEqual(len(layers), 1)
        self.assertEqual(layers[0]["vectDef"], "M10 10L90 10L90 90L10 90ZM30 30L30 70L70 70L70 30Z")
        generate(layers)

    def test_colors_background_and_scale(self):
        rows = [[self.clear]*4 + [self.sky]*4 + [self.ink]*4 for _ in range(6)]
        self.path.write_bytes(png(rows, channels=3))
        layers, removed = self.trace(background="#00ff00", smooth=0.6)
        self.assertEqual([layer["colorId"] for layer in layers], ["GR002", "BL002"])
        self.assertTrue(all("C" in layer["vectDef"] for layer in layers))
        self.assertEqual(layers[0]["vectViewbox"], "0 0 200.0 100")
        self.assertFalse(removed)

    def test_speck_report(self):
        rows = [[self.ink]*4 + [self.clear]*6 for _ in range(10)]
        rows[6][8] = self.sky
        self.path.write_bytes(png(rows))
        layers, removed = self.trace()
        self.assertEqual(removed, {"BL002": 1})
        self.assertEqual(len(layers), 1)
        self.assertEqual(len(self.trace(min_area=1)[0]), 2)

    def test_all_png_filters(self):
        rows = [[(255, 255, 255, 255)]*5 for _ in range(5)]
        self.path.write_bytes(png(rows, filtered=True))
        self.assertEqual(self.trace()[0][0]["vectDef"], "M0 0L100 0L100 100L0 100Z")

    def test_sheet_regions_match_separate_sources(self):
        rows = [[self.clear]*21 for _ in range(19)]
        for j in range(19):
            for i in range(21):
                if (2 <= i < 8 or 12 <= i < 19) and (2 <= j < 7 or 11 <= j < 17):
                    rows[j][i] = self.ink if i < 10 else self.sky
        self.path.write_bytes(png(rows))
        sheet = SpriteSheet(self.path, 2, 2)
        self.assertEqual(sheet.cell(1, 1), (10, 9, 21, 19))
        for col, row in [(0, 0), (1, 0), (0, 1), (1, 1)]:
            region = sheet.cell(col, row)
            x, y, right, bottom = region
            self.path.write_bytes(png([line[x:right] for line in rows[y:bottom]]))
            traced = sheet.trace(region, self.palette, 9.625, 8, margin=2)
            self.assertEqual(traced, self.trace())
            self.assertEqual(traced[0][0]["colorId"], "BL002" if col else "GR002")
            generate(traced[0])

    def test_sheet_edge_check_precedes_sampling(self):
        rows = [[self.clear]*32 for _ in range(16)]
        for j in range(3, 13):
            rows[j][3:13] = [self.ink]*10
        rows[0][15] = self.sky
        self.path.write_bytes(png(rows))
        sheet = SpriteSheet(self.path, 2, 1)
        with self.assertRaisesRegex(ValueError, "ink in margin"):
            sheet.trace(sheet.cell(0, 0), self.palette, 9.625, 8, resolution=4)
        layers, removed = sheet.trace((1, 1, 15, 15), self.palette, 9.625, 8)
        self.assertFalse(removed)
        self.assertEqual(len(layers), 1)
        with self.assertRaisesRegex(ValueError, "no visible artwork"):
            sheet.trace(sheet.cell(1, 0), self.palette, 9.625, 8)

    def test_opaque_sheet_with_two_novelties(self):
        rows = [[self.clear]*20 for _ in range(10)]
        for j in range(2, 8):
            rows[j][2:8] = [self.ink]*6
            rows[j][12:18] = [self.sky]*6
        self.path.write_bytes(png(rows, channels=3))
        sheet = SpriteSheet(self.path, 2, 1)
        art = {}
        for i, key in enumerate(("BGN001", "BGN014")):
            art[key], removed = sheet.trace(sheet.cell(i, 0), self.palette, 9.625, 8,
                                            background="#00ff00")
            self.assertFalse(removed)
        recipe = dict(name="Test", novelties=2, noveltyMode="extras", noveltyKeys=list(art),
                      noveltyArt=art, overrides={uid: {"cap": "BL023", "legend": "GR002"} for uid in art})
        board = yuzu.generate(yuzu.preset_design("ansi-75"), json.loads(json.dumps(recipe)))
        self.assertEqual(yuzu.validate(board), [])
        self.assertEqual(len(board["layoutKeys"]), 83)
        for key, color in (("NV001", "GR002"), ("NV002", "BL002")):
            self.assertEqual(board["keys"][key]["layers"][0]["colorId"], color)

    def test_resolution_at_rounding_boundary(self):
        rows = [[self.clear]*25 for _ in range(25)]
        for row in rows:
            row[1] = self.ink
        self.path.write_bytes(png(rows))
        layers, _ = self.trace(resolution=7)
        self.assertIn("14.2857", layers[0]["vectDef"])

    def test_staggered_gutters(self):
        rows = [[self.clear]*24 for _ in range(24)]
        for y in range(24):
            if 1 <= y < 14 or 16 <= y < 23:
                rows[y][2:10] = [self.ink]*8
            if 1 <= y < 8 or 10 <= y < 23:
                rows[y][14:22] = [self.sky]*8
        self.path.write_bytes(png(rows))
        sheet = SpriteSheet(self.path, 2, 2)
        for column, gap in enumerate((15, 9)):
            for row, (top, bottom) in enumerate(((0, gap), (gap, 24))):
                with self.assertRaisesRegex(ValueError, "ink in margin"):
                    sheet.trace(sheet.cell(column, row), self.palette, 9.625, 8)
                bounds = (12*column, top, 12*(column+1), bottom)
                layers, removed = sheet.trace(bounds, self.palette, 9.625, 8)
                self.assertEqual(len(layers), 1)
                self.assertFalse(removed)
                self.assertEqual(layers[0]["vectDef"].count("M"), 1)

    def test_invalid_sheet_requests(self):
        self.path.write_bytes(png([[self.clear]*10]*10))
        sheet = SpriteSheet(self.path, 1, 1)
        for fn in (lambda: SpriteSheet(self.path, 0, 2),
                   lambda: SpriteSheet(self.path, 11, 1),
                   lambda: sheet.cell(1, 0),
                   lambda: sheet.cell(0, -1),
                   lambda: sheet.trace((0, 0, 11, 10), self.palette, 9, 8),
                   lambda: sheet.trace(sheet.cell(0, 0), self.palette, 9, 8, margin=5)):
            with self.assertRaises(ValueError):
                fn()

    def test_invalid_sources(self):
        for raw in (b"invalid", png([[self.clear]]), png([[self.ink]], depth=16),
                    png([[self.ink]])[:-6]):
            self.path.write_bytes(raw)
            with self.assertRaises(ValueError):
                self.trace()
