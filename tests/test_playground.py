import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents/skills/yuzuforge/scripts"
sys.path.insert(0, str(SCRIPTS))
import yuzu


class PlaygroundTests(unittest.TestCase):
    def setUp(self):
        self.base = yuzu.catalog("example")
        self.partial = {
            "keycapProfileId": "cherry", "printType": "dyesub", "keyboard": "customlayout",
            "language": None, "name": None, "author": None,
            "layoutKeys": self.base["layoutKeys"][:2],
            "keys": {"BGN001": {"colorId": "GR001", "layers": [
                {"textLabel": "esc", "textFontId": 25, "textSize": 4.5, "colorId": "GR002"}
            ]}},
            "keyTemplates": {}
        }

    def test_import_defaults(self):
        original = copy.deepcopy(self.partial)
        warnings = yuzu.validate(self.partial, playground=True)
        self.assertTrue(any("DEFAULT" in w for w in warnings))
        self.assertTrue(any("FIT" in w for w in warnings))
        self.assertEqual(self.partial, original)
        self.partial.update(keyboard=None, designUrl=None)
        del self.partial["keyTemplates"]
        yuzu.validate(self.partial, playground=True)

    def test_required_fields(self):
        for key in ("language", "name", "author", "keyboard", "layoutKeys", "keys",
                    "printType", "keycapProfileId"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                yuzu.validate({k: v for k, v in self.partial.items() if k != key}, playground=True)

    def test_complete_mode_protects_generation(self):
        for changes in ({"keys": {}}, {"keyTemplates": {}}, {"author": None}, {"name": None}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                yuzu.validate({**self.base, **changes})

    def test_invalid_explicit_data(self):
        layer = self.partial["keys"]["BGN001"]["layers"][0]
        for field, value in (("x", None), ("id", 1), ("colorId", "missing"), ("textSize", -2)):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                data = copy.deepcopy(self.partial)
                data["keys"]["BGN001"]["layers"][0] = {**layer, field: value}
                yuzu.validate(data, playground=True)

    def test_catalog_ids(self):
        for item in yuzu.catalog("languages"):
            yuzu.validate({**self.base, "language": item["id"]})
        for alphabet in yuzu.catalog("sublegends")["layers"]:
            yuzu.validate({**self.base, "layers": [alphabet]})
        for changes in ({"language": "it"}, {"language": "hiragana"}, {"layers": ["italian"]},
                        {"layers": [{}]}, {"layers": "hangul"}, {"printType": "unknown"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                yuzu.validate({**self.partial, **changes}, playground=True)

    def test_recipe_metadata_only(self):
        before = copy.deepcopy(self.base)
        yuzu.generate(self.base, {"name": "Sample", "language": "italian", "sublegends": ["hangul"]})
        self.assertEqual(self.base, {**before, "name": "Sample", "language": "italian", "layers": ["hangul"]})
        yuzu.generate(self.base, {"name": "Inherited"})
        self.assertEqual(self.base["layers"], ["hangul"])
        yuzu.generate(self.base, {"name": "Reset", "language": None, "sublegends": []})
        self.assertEqual(self.base, {**before, "name": "Reset"})

    def test_import_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "partial.json"
            payload = json.dumps(self.partial)
            path.write_text(payload, encoding="utf8")
            args = [sys.executable, "-B", str(SCRIPTS / "yuzu.py"), "validate", str(path),
                    "--playground", "--palette"]
            result = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("2 keys", result.stdout)
            self.assertEqual(subprocess.run(args + ["--strict"], capture_output=True).returncode, 1)
            self.assertEqual(path.read_text(encoding="utf8"), payload)
