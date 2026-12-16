import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/yuzuforge/scripts"))
import yuzu


class PrintTests(unittest.TestCase):
    def test_material_is_review_metadata(self):
        data = yuzu.generate(yuzu.catalog("example"), {"name": "Trial", "material": "ABS"})
        self.assertNotIn("material", data)
        self.assertIn("ABS", yuzu.validate(data, material="abs")[0])
        self.assertFalse(yuzu.validate(data, material="pbt"))
        with self.assertRaises(ValueError):
            yuzu.generate(data, {"name": "Trial", "material": " "})

    def test_thin_gap_and_scale(self):
        data = yuzu.catalog("example")
        layer = data["keys"]["BGN071"]["layers"][0]
        layer.update(vectViewbox="0 0 100 100", vectScale=30,
                     vectDef="M0 0H48V100H0Z M52 0H100V100H52Z")
        self.assertTrue(any("PRINT BGN071" in w for w in yuzu.validate(data)))
        layer["vectScale"] = 40
        self.assertFalse(any("PRINT" in w for w in yuzu.validate(data)))

    def test_small_text_and_icon(self):
        data = yuzu.catalog("example")
        data["keys"]["BGN001"]["layers"][0]["textSize"] = 1
        data["keys"]["BGN071"]["layers"][0]["vectScale"] = 3
        warnings = yuzu.validate(data)
        for key in ("BGN001", "BGN071"):
            self.assertTrue(any("PRINT " + key in w for w in warnings))
