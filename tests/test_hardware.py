"""Regression tests for board identification, kit inventory and case suggestions."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents/skills/yuzuforge/scripts"
sys.path.insert(0, str(SCRIPTS))
import yuzu


class HardwareTests(unittest.TestCase):
    def test_lookup(self):
        catalog = yuzu.catalog("layouts")
        self.assertIn("--layout athena75", yuzu.search_boards("Athena 75", catalog)[0])
        hits = yuzu.search_boards("Keychron Q1 Max", catalog * 2)
        self.assertEqual(len(hits), 1)
        self.assertIn("generic candidate ansi-75", hits[0])
        self.assertFalse(yuzu.search_boards("Unknown XYZ9001", catalog))
        with self.assertRaises(ValueError):
            yuzu.search_boards(" ", catalog)

    def test_size_filter_and_nonstandard_board(self):
        catalog = yuzu.catalog("layouts")
        hits = yuzu.search_boards("65%", catalog)
        self.assertTrue(hits)
        self.assertTrue(all("65percent" in line for line in hits))
        for flag in ("split", "ortho"):
            entry = dict(catalog[0], formFactor="75percent", **{flag: True})
            local, candidate = yuzu.search_boards("75%", [entry])
            self.assertIn("local profile", local)
            self.assertIn("check geometry", candidate)

    def test_athena_and_shared_inventory(self):
        board = yuzu.preset_design("athena75")
        self.assertEqual(board, yuzu.read(ROOT / "examples/athena75.base.json"))
        for layout in ("ansi-75", "athena75"):
            kit = yuzu.preset_design(layout, "compatibility-kit")
            self.assertEqual(len(kit["keys"]), 98)
            self.assertEqual(yuzu.validate(kit), [])
            for target in ("ansi-75", "athena75"):
                yuzu.check_coverage(kit, yuzu.preset_design(target), True)
        with self.assertRaisesRegex(ValueError, "page-up 1u R1"):
            yuzu.check_coverage(yuzu.preset_design("ansi-75"), board, True)

    def test_coverage_counts_sizes_rows_and_duplicates(self):
        kit = yuzu.preset_design("ansi-65")
        board = yuzu.preset_design("ansi-65")
        key = board["layoutKeys"][0]
        key["rowNumber"] = 4
        with self.assertRaisesRegex(ValueError, "missing caps"):
            yuzu.check_coverage(kit, board, True)
        yuzu.check_coverage(kit, board, False)
        board["layoutKeys"].append(key.copy())
        with self.assertRaisesRegex(ValueError, "1 x"):
            yuzu.check_coverage(kit, board, False)
        key["sizeId"] = "2u"
        with self.assertRaisesRegex(ValueError, "2u"):
            yuzu.check_coverage(kit, board, False)
        board["keycapProfileId"] = "kam"
        with self.assertRaisesRegex(ValueError, "incompatible"):
            yuzu.check_coverage(kit, board, False)

    def test_case_styles(self):
        colors = yuzu.color_map()
        for case in ("#443D4D", "FFFFFF", "000000"):
            for style in yuzu.STYLES:
                accent = colors["OG024"] if style == "accent" else None
                nearest, pairs = yuzu.match_case(colors, case, style, accent)
                self.assertIn(nearest, colors)
                self.assertEqual(set(pairs), {"alphas", "modifiers", "accent"})
                self.assertEqual(len({cap for cap, _, _ in pairs.values()}), 3)
                for cap, ink, ratio in pairs.values():
                    self.assertIn(cap, colors)
                    self.assertIn(ink, colors)
                    self.assertGreaterEqual(ratio, 3)
                if accent:
                    self.assertEqual(colors[pairs["accent"][0]], accent)
        for args in (("bad", "harmony"), ("AAAAAA", "accent"), ("AAAAAA", "contrast", "FFFFFF")):
            with self.assertRaises(ValueError):
                yuzu.match_case(colors, *args)

    def test_hardware_accent_takes_priority(self):
        colors = yuzu.color_map()
        _, pairs = yuzu.match_case(colors, "443D4D", "accent", colors["PL004"])
        self.assertEqual(pairs["accent"][0], "PL004")
        self.assertNotEqual(pairs["alphas"][0], "PL004")

    def test_cli(self):
        def run(*args):
            return subprocess.run([sys.executable, "-B", SCRIPTS / "yuzu.py", *args],
                                  capture_output=True, text=True, check=True).stdout

        self.assertIn("local profile", run("boards", "Athena75"))
        self.assertIn("modifiers", run("case", "443D4D"))
        with tempfile.TemporaryDirectory() as folder:
            recipe = Path(folder) / "recipe.json"
            recipe.write_text('{"name":"Studio"}', encoding="utf-8")
            output = Path(folder) / "board.json"
            options = ("--layout", "athena75", "--mode", "compatibility-kit", "--strict")
            run("generate", recipe, output, *options)
            for board in ("ansi-75", ROOT / "examples/athena75.base.json"):
                self.assertIn("inventory covers", run("validate", output, *options, "--covers", board))
