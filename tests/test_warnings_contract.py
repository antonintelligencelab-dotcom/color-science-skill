"""No warning printed by the measuring tool may be lost on the way to the user."""
import contextlib
import io
import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from answer_block import missing_warnings  # noqa: E402
from scripts import measure_roi  # noqa: E402


def _png16_srgb(path: Path) -> None:
    """A 16-bit RGBA PNG with an sRGB chunk, like a Final Cut Pro "Save Current Frame" export."""
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    row = b"\x00" + struct.pack(">4H", 30000, 20000, 10000, 65535) * 8
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 16, 6, 0, 0, 0))
                     + chunk(b"sRGB", b"\x00") + chunk(b"IDAT", zlib.compress(row * 8)) + chunk(b"IEND", b""))


def _block(warnings_line: str) -> str:
    return f"Command / Output\nCommand: ...\nlimits: Screenshot pixels only.\n{warnings_line}\n"


class WarningsContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "frame.png"
            _png16_srgb(png)
            out = io.StringIO()
            argv, sys.argv = sys.argv, ["measure_roi", str(png), "--mode", "screenshot"]
            try:
                with contextlib.redirect_stdout(out):
                    measure_roi.main()
            except SystemExit as stop:
                assert not stop.code
            finally:
                sys.argv = argv
        cls.output = json.loads(out.getvalue())
        cls.warnings = cls.output["warnings"]

    def test_fcp_style_frame_prints_two_warnings(self):
        self.assertEqual(len(self.warnings), 2)
        self.assertIn("16-bit source reduced", self.warnings[0])
        self.assertIn("sRGB chunk", self.warnings[1])

    def test_complete_line_passes(self):
        self.assertEqual(missing_warnings(self.output, _block("warnings: " + " | ".join(self.warnings))), [])

    def test_losing_either_warning_fails(self):
        for kept, lost in (self.warnings, self.warnings[::-1]):
            self.assertEqual(missing_warnings(self.output, _block("warnings: " + kept)), [lost])

    def test_shortened_warning_fails(self):
        self.assertTrue(missing_warnings(self.output, _block("warnings: 16-bit reduced | sRGB is a tag")))

    def test_missing_line_none_or_warnings_elsewhere_fail(self):
        self.assertTrue(missing_warnings(self.output, _block("")))
        self.assertTrue(missing_warnings(self.output, _block("warnings: none")))
        self.assertTrue(missing_warnings(self.output, _block("warnings: none") + " | ".join(self.warnings)))

    def test_empty_list_needs_explicit_none(self):
        clean = {"warnings": []}
        self.assertEqual(missing_warnings(clean, _block("warnings: none")), [])
        self.assertTrue(missing_warnings(clean, _block("")))

    def test_skill_asks_for_a_separate_complete_line(self):
        block = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("## Command / Output block", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(block, r"(?m)^limits: ")
        self.assertRegex(block, r"(?m)^warnings: .*complete and word for word.*none")
        self.assertIn("never drop, merge, shorten", block)
        self.assertNotIn("shortened but not changed", block)


if __name__ == "__main__":
    unittest.main()
