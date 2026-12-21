import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_itz


def fixture_font(path):
    pen = TTGlyphPen(None)
    pen.moveTo((0, 0))
    pen.lineTo((500, 0))
    pen.lineTo((500, 600))
    pen.lineTo((0, 600))
    pen.closePath()
    glyph = pen.glyph()
    order = [".notdef", "A"]
    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(order)
    builder.setupCharacterMap({65: "A"})
    builder.setupGlyf({name: glyph for name in order})
    builder.setupHorizontalMetrics({name: (600, 0) for name in order})
    builder.setupHorizontalHeader(ascent=800, descent=-200)
    builder.setupNameTable({"familyName": "Test Fixture", "styleName": "Regular"})
    builder.setupOS2(usWeightClass=400)
    builder.setupPost()
    builder.setupMaxp()
    builder.save(path)


class PackageTests(unittest.TestCase):
    def test_package_keeps_original_ttf_and_required_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "fixture.ttf"
            package = root / "test.itz"
            fixture_font(source)
            arguments = dict(
                source=source,
                output=package,
                title="测试 Font",
                author="Unit test",
                package_id="A4123401",
                description="Fixture",
            )
            result_hash, font_hash = build_itz.build_package(**arguments)
            self.assertEqual(font_hash, hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertEqual(result_hash, hashlib.sha256(package.read_bytes()).hexdigest())
            build_itz.build_package(**arguments)
            self.assertEqual(result_hash, hashlib.sha256(package.read_bytes()).hexdigest(),
                             "Identical inputs should produce identical archives")
            with ZipFile(package) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(archive.read("fonts/测试 Font.ttf"), source.read_bytes())
                xml = ElementTree.fromstring(archive.read("description.xml"))
                self.assertEqual(xml.findtext("id"), "A4123401")
                self.assertEqual(xml.findtext("id3"), "A4123401")
                self.assertEqual(xml.find("titles/title").text, "测试 Font")
            self.assertTrue(package.with_suffix(".itz.sha256").is_file())

    def test_command_line_interface(self):
        import subprocess
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = root / "fixture.ttf"
            fixture_font(fixture)
            output = root / "cli.itz"
            subprocess.run([
                sys.executable,
                str(Path(__file__).resolve().parents[1] / "scripts" / "build_itz.py"),
                "--ttf", str(fixture), "--output", str(output),
                "--title", "Font", "--package-id", "A4123401",
            ], check=True)
            self.assertTrue(output.is_file())

    def test_description_includes_ai_font_bypass_identity(self):
        text = build_itz.description_xml("Font", "Author", "A4991002", "Demo")
        self.assertIn("<id>A4991002</id>", text)
        self.assertIn("<id3>A4991002</id3>", text)
        self.assertIn("<uid>991002</uid>", text)

    def test_rejects_font_path_traversal_title(self):
        with self.assertRaises(ValueError):
            build_itz.description_xml("../bad", "Author", "A4TEST", "Demo")

    def test_public_repository_policy(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "verify_repository.py"
        import subprocess
        subprocess.run([sys.executable, str(script)], check=True)


if __name__ == "__main__":
    unittest.main()
