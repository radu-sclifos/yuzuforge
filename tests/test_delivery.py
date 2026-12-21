"""Verify artwork delivery across detached and integrated keycaps."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/yuzuforge/scripts"))
import yuzu
from delivery import prepare, svg_layer, write_delivery


class DeliveryTests(unittest.TestCase):
    def test_upload_limit_counts_path_characters(self):
        layer = dict(id="test", vectViewbox="0 0 100 100", vectScale=40,
                     vectDef="M0 0L1 0L1 1Z".ljust(100_000))
        self.assertGreater(len(svg_layer(layer, "#ffffff")), 100_000)
        layer["vectDef"] += " "
        with self.assertRaisesRegex(ValueError, "100,000"):
            svg_layer(layer, "#ffffff")

    def test_detached_artwork_round_trip(self):
        source = yuzu.generate(yuzu.catalog("example"), dict(
            name="Dawn", novelties=1, noveltyKeys=["BGN001"], noveltyMode="extras",
            noveltyAccent="BL013"))
        layers = source["keys"]["NV001"]["layers"]
        design, files = prepare(source, ["NV001"], yuzu.color_map())
        self.assertTrue(layers)
        self.assertEqual(design["keys"]["NV001"]["layers"], [])
        self.assertEqual(design["keys"]["BGN001"], source["keys"]["BGN001"])
        yuzu.same_layout(design, source)
        with TemporaryDirectory() as temp:
            path = Path(temp) / "kit.zip"
            write_delivery(path, design, files)
            with ZipFile(path) as archive:
                self.assertEqual(json.loads(archive.read("design.json")), design)
                names = [name for name in archive.namelist() if name.endswith(".svg")]
                self.assertEqual(len(names), len(layers))
                for name, layer in zip(names, layers):
                    root = ElementTree.fromstring(archive.read(name))
                    self.assertEqual(root.attrib["viewBox"], layer["vectViewbox"])
                    self.assertEqual(root[0].attrib["d"], layer["vectDef"])
                    self.assertEqual(root[0].attrib["fill"], yuzu.color_map()[layer["colorId"]])
            with self.assertRaises(FileExistsError):
                write_delivery(path, design, files)

    def test_blank_and_invalid_targets(self):
        source = yuzu.catalog("example")
        for targets in ([], ["missing"], ["BGN001", "BGN001"]):
            with self.assertRaises(ValueError):
                prepare(source, targets, {}, blank=True)
        design, files = prepare(source, ["BGN001"], {}, blank=True)
        self.assertFalse(files)
        self.assertEqual(design["keys"]["BGN001"]["layers"], [])
        self.assertTrue(source["keys"]["BGN001"]["layers"])
