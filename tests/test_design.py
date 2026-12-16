import copy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents/skills/yuzuforge/scripts"
sys.path.insert(0, str(SCRIPTS))
import yuzu
from design_checks import contrast, find_swatches, palette_report


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.base = yuzu.catalog("example")
        self.design = copy.deepcopy(self.base)
        self.esc = self.design["keys"]["BGN001"]["layers"][0]

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPTS / "yuzu.py"), *args],
                              capture_output=True, text=True, cwd=ROOT)

    def test_contrast(self):
        self.assertEqual(contrast("#ffffff", "#000000"), 21)
        self.assertEqual(contrast("#008080", "#008080"), 1)
        self.assertAlmostEqual(contrast("#777777", "#ffffff"), 4.478, places=3)
        self.assertEqual(contrast("#234567", "#89abcd"), contrast("#89abcd", "#234567"))

    def test_swatches(self):
        colors = yuzu.color_map()
        self.assertEqual(find_swatches("#c2cbb5", colors, None, 3)[0][:2], (0, "GN002"))
        matches = find_swatches("FCF8ED", colors, "GN009", 4.5)
        self.assertEqual(matches[0][1], "GR002")
        self.assertTrue(all(match[-1] >= 4.5 for match in matches))
        for args in (("bad", None, 3), ("ffffff", "bad", 3), ("ffffff", "GN009", 21)):
            with self.assertRaises(ValueError):
                find_swatches(args[0], colors, *args[1:])

    def test_low_contrast_vector(self):
        self.design["keys"]["BGN079"]["layers"][0]["colorId"] = "GR001"
        self.assertTrue(any("CONTRAST" in w and "BGN079" in w for w in yuzu.validate(self.design)))

    def test_edge_and_overlap(self):
        self.esc["textLabel"] = "Extra long text"
        self.assertTrue(any("FIT" in w and "BGN001" in w for w in yuzu.validate(self.design)))
        self.esc["textLabel"] = "Esc"
        self.design["keys"]["BGN001"]["layers"].append(dict(self.esc, id="double"))
        self.assertTrue(any("OVERLAP" in w and "double" in w for w in yuzu.validate(self.design)))

    def test_vector_size(self):
        self.design["keys"]["BGN071"]["layers"][0]["vectScale"] = 150
        self.assertTrue(any("FIT" in w and "BGN071" in w for w in yuzu.validate(self.design)))

    def test_profile_fallback(self):
        self.design["keycapProfileId"] = "kam"
        self.esc["x"] = 50
        warnings = yuzu.validate(self.design)
        self.assertTrue(any("geometry unchecked" in w for w in warnings))
        self.assertFalse(any("exceed" in w for w in warnings))

    def test_after_rain(self):
        expected = yuzu.read(ROOT / "examples/after-rain.json")
        actual = yuzu.generate(self.design, yuzu.read(ROOT / "examples/after-rain.recipe.json"))
        self.assertEqual(actual, expected)
        self.assertEqual(yuzu.validate(actual, 4.5), [])
        yuzu.same_layout(actual, self.base)
        report = list(palette_report(actual, yuzu.color_map()))
        self.assertEqual(len(report), 7)
        self.assertIn("5.20:1", report[3])
        self.assertIn("6.02:1", report[4])

    def test_recolor_scope(self):
        self.design["layoutKeys"].reverse()
        self.esc["colorId"] = "GR002"
        yuzu.check_recolor(self.design, self.base)
        self.esc["x"] += 1
        with self.assertRaisesRegex(ValueError, "BGN001"):
            yuzu.check_recolor(self.design, self.base)
        self.esc["x"] -= 1
        self.design["keyTemplates"]["BGN001"] = "other"
        with self.assertRaisesRegex(ValueError, "keyTemplates"):
            yuzu.check_recolor(self.design, self.base)

    def test_cli_recolor(self):
        result = self.cli("validate", "examples/laguna.json", "--recolor-of", yuzu.ASSETS / "example.json")
        self.assertEqual(result.returncode, 1)
        self.assertIn("BGN001", result.stderr)

    def test_strict_before_write(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "new.json"
            args = ("generate", "examples/laguna.recipe.json", out, "--min-contrast", "7")
            blocked = self.cli(*args, "--strict")
            self.assertEqual(blocked.returncode, 1)
            self.assertIn("CONTRAST", blocked.stdout)
            self.assertFalse(out.exists())
            result = self.cli(*args)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(yuzu.read(out), yuzu.read(ROOT / "examples/laguna.json"))

    def test_threshold(self):
        for value in (0, 22, float("nan"), float("inf")):
            with self.assertRaisesRegex(ValueError, "min-contrast"):
                yuzu.validate(self.design, value)
