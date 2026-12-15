import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/yuzuforge"
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import yuzu
import build_layouts


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.presets = {slug: yuzu.catalog("layouts/" + slug) for slug in yuzu.PRESETS}

    def test_rebuild(self):
        rebuilt = build_layouts.build()
        self.assertEqual(set(rebuilt), set(self.presets))
        for slug, design in self.presets.items():
            self.assertEqual(json.loads(rebuilt[slug]), design)
            self.assertEqual(yuzu.validate(design), [])

    def test_shared_keys(self):
        for slug, count in (("ansi-104", 104), ("ansi-108", 108), ("universal-kit", 144)):
            design = self.presets[slug]
            kit = self.presets["universal-kit"]
            self.assertEqual(len(design["layoutKeys"]), count)
            self.assertEqual(design["layoutKeys"], kit["layoutKeys"][:count])
            for field in ("keys", "keyTemplates"):
                for uid, value in design[field].items():
                    self.assertEqual(value, kit[field][uid])

    def test_full_size(self):
        keys = self.presets["ansi-104"]["layoutKeys"]
        sizes = yuzu.catalog("sizes")
        pad = [k for k in keys if k["x"] >= 18.5]
        self.assertEqual(len(pad), 17)
        self.assertEqual({k["labelId"] for k in pad},
                         {i["labelId"] for i in yuzu.catalog("labels") if i["labelId"].startswith("numpad-")})
        self.assertEqual({k["labelId"] for k in keys if k["sizeId"] == "1uh"}, {"F", "J", "numpad-5"})
        self.assertEqual({k["labelId"] for k in keys if k["sizeId"] == "2uv"}, {"numpad-plus", "numpad-enter"})
        self.assertEqual([k["sizeId"] for k in pad if k["labelId"] == "numpad-0"], ["2u"])
        self.assertEqual([k["sizeId"] for k in keys if k["labelId"] == "shift"], ["2.25u", "2.75u"])
        for y in (1.5, 2.5, 3.5, 4.5, 5.5):
            row = [k for k in keys if k["x"] < 15 and k["y"] == y]
            self.assertEqual(sum(sizes[k["sizeId"]]["width"] for k in row), 15)
        self.assertEqual(sum(sizes[k["sizeId"]]["width"] * sizes[k["sizeId"]]["height"] for k in pad), 20)

    def test_macros(self):
        macros = self.presets["ansi-108"]["layoutKeys"][104:]
        self.assertEqual([(k["labelId"], k["x"], k["y"]) for k in macros],
                         [(f"m{n+1}", 18.5 + n, 0) for n in range(4)])

    def test_spares(self):
        extra = self.presets["universal-kit"]["layoutKeys"][108:]
        self.assertTrue(all(k["y"] >= 7 for k in extra))
        self.assertEqual({k["sizeId"] for k in extra if k["labelId"] == "space"},
                         {"7ux", "6ux", "2.25ux", "2.75ux", "1ux", "2ux"})
        for label in ("cmd", "opt"):
            self.assertEqual(sum(k["labelId"] == label for k in extra), 2)
        self.assertTrue({"iso-enter", "iso-hash", "iso-backslash", "altgr"} <= {k["labelId"] for k in extra})

    def test_night_ferry(self):
        base = yuzu.catalog("layouts/ansi-108")
        output = yuzu.read(ROOT / "examples/night-ferry-108.json")
        yuzu.check_recolor(output, base)
        self.assertEqual(yuzu.validate(output, 4.5), [])
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "design.json"
            args = [sys.executable, "-B", str(SKILL / "scripts/yuzu.py"), "generate",
                    str(ROOT / "examples/night-ferry-108.recipe.json"), str(out), "--layout", "ansi-108"]
            subprocess.run(args + ["--strict"], cwd=folder, capture_output=True, check=True)
            self.assertEqual(yuzu.read(out), output)
            conflict = subprocess.run(args + ["--base", str(out)], cwd=folder, capture_output=True)
            self.assertEqual(conflict.returncode, 2)

    def test_fit_modes(self):
        counts = {"ansi-60": (61, 73), "ansi-65": (68, 82), "ansi-75": (81, 96),
                  "ansi-tkl": (87, 99), "ansi-96": (100, 114),
                  "ansi-104": (104, 116), "ansi-108": (108, 120)}
        for slug, (count, total) in counts.items():
            with self.subTest(slug=slug):
                board = yuzu.preset_design(slug, "exact-fit")
                kit = yuzu.preset_design(slug, "compatibility-kit")
                self.assertEqual(board, self.presets[slug])
                self.assertEqual(len(board["keys"]), count)
                self.assertEqual(len(kit["keys"]), total)
                self.assertEqual(kit["layoutKeys"][:count], board["layoutKeys"])
                self.assertEqual(yuzu.validate(kit), [])
                for field in ("keys", "keyTemplates"):
                    for uid, value in board[field].items():
                        self.assertEqual(kit[field][uid], value)
                extras = kit["layoutKeys"][count:]
                for label in ("cmd", "opt"):
                    self.assertEqual(sum(k["labelId"] == label for k in extras), 2)
                self.assertTrue(any(k["labelId"] == "shift" for k in extras))
                self.assertGreater(min(k["y"] for k in extras), max(k["y"] for k in board["layoutKeys"]) + 1)

    def test_compact_geometry(self):
        yuzu.same_layout(self.presets["ansi-75"], yuzu.catalog("example"))
        for slug in ("ansi-60", "ansi-65", "ansi-75", "ansi-tkl", "ansi-96"):
            keys = self.presets[slug]["layoutKeys"]
            labels = [k["labelId"] for k in keys]
            self.assertEqual(sum(label.startswith("arrow-") for label in labels), 0 if slug == "ansi-60" else 4)
            self.assertEqual(sum(label.startswith("numpad-") for label in labels), 17 if slug == "ansi-96" else 0)
            self.assertEqual(sum(f"f{i}" in labels for i in range(1, 13)), 0 if slug in ("ansi-60", "ansi-65") else 12)
            self.assertEqual([k["sizeId"] for k in keys if k["labelId"] == "space"], ["6.25ux"])
            self.assertEqual([k["sizeId"] for k in keys if k["labelId"] == "shift"][-1],
                             "2.75u" if slug in ("ansi-60", "ansi-tkl") else "1.75u")
        tkl = [k for k in self.presets["ansi-104"]["layoutKeys"] if k["x"] < 18.5]
        self.assertEqual(self.presets["ansi-tkl"]["layoutKeys"], tkl)
        zero = next(k for k in self.presets["ansi-96"]["layoutKeys"] if k["labelId"] == "numpad-0")
        self.assertEqual((zero["sizeId"], zero["x"]), ("1u", 16))

    def test_universal_is_fixed(self):
        self.assertEqual(yuzu.preset_design("universal-kit", "compatibility-kit"), self.presets["universal-kit"])
        with self.assertRaisesRegex(ValueError, "exact fit"):
            yuzu.preset_design("universal-kit", "exact-fit")

    def test_cli_fit_and_validation(self):
        def run(*args):
            return subprocess.run([sys.executable, "-B", str(SKILL / "scripts/yuzu.py"), *args],
                                  capture_output=True, text=True, cwd=ROOT)

        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "kit.json"
            recipe = "examples/laguna.recipe.json"
            kit = ["--layout", "ansi-75", "--mode", "compatibility-kit", "--strict"]
            self.assertEqual(run("generate", recipe, out, *kit).returncode, 0)
            self.assertEqual(run("validate", out, *kit).returncode, 0)
            self.assertEqual(run("validate", out, "--layout", "ansi-75").returncode, 1)
            data = yuzu.read(out)
            self.assertEqual(data["keys"]["SP001"]["layers"][0]["colorId"], "BL013")
            self.assertEqual(run("generate", recipe, Path(folder) / "bad.json", "--base",
                                 str(yuzu.ASSETS / "example.json"), "--mode", "compatibility-kit").returncode, 1)
            self.assertFalse((Path(folder) / "bad.json").exists())
            data["layoutKeys"][-1]["rowNumber"] = 3
            out.write_text(json.dumps(data), encoding="utf8")
            self.assertIn("rowNumber", run("validate", out, *kit).stderr)

    def test_sculpted_rows(self):
        for slug in yuzu.PRESETS:
            with self.subTest(slug=slug):
                design = yuzu.preset_design(slug, "compatibility-kit")
                rows = {}
                for key in design["layoutKeys"]:
                    self.assertEqual(rows.setdefault(key["y"], key["rowNumber"]), key["rowNumber"])
                self.assertEqual(yuzu.validate(design), [])

    def test_mixed_spare_row_warning(self):
        design = yuzu.preset_design("ansi-75", "compatibility-kit")
        extras = {k["id"]: k for k in design["layoutKeys"][81:]}
        self.assertEqual([extras[f"SP{i:03}"]["rowNumber"] for i in range(1, 6)], [2, 2, 3, 4, 1])
        extras["SP005"].update(x=3, y=extras["SP001"]["y"])
        messages = [w for w in yuzu.validate(design) if w.startswith("ROW ")]
        self.assertEqual(len(messages), 1)
        self.assertIn("R1 (SP005)", messages[0])
        self.assertIn("R2 (SP001)", messages[0])
        design["keycapProfileId"] = "kam"
        self.assertFalse(any(w.startswith("ROW ") for w in yuzu.validate(design)))
