"""Capability check: proves code execution by printed identity and inspects a received file.

Standard library only, so the check itself runs wherever Python runs.
"""
import contextlib
import hashlib
import io
import json
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from scripts import capability_check as cc

ROOT = Path(__file__).resolve().parents[1]


def _blob(p: Path) -> str:
    d = p.read_bytes()
    return hashlib.sha1(b"blob %d\x00" % len(d) + d).hexdigest()


def _png(path: Path, bit_depth: int, color_type: int, srgb: bool, w: int = 2, h: int = 2) -> bytes:
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ch = {0: 1, 2: 3, 6: 4}[color_type]
    row = b"\x00" + b"\x80" * (w * ch * bit_depth // 8)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, bit_depth, color_type, 0, 0, 0))
    if srgb:
        data += chunk(b"sRGB", b"\x00")
    data += chunk(b"IDAT", zlib.compress(row * h)) + chunk(b"IEND", b"")
    path.write_bytes(data)
    return data


def run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cc.main(argv)
    return code, out.getvalue()


class CapabilityCheck(unittest.TestCase):
    def test_identity_is_computed_from_files_that_ran(self):
        rep = cc.environment_report()
        self.assertEqual(rep["tool"]["git_blob_sha1"], _blob(ROOT / "scripts" / "capability_check.py"))
        self.assertEqual(rep["skill_md_git_blob_sha1"], _blob(ROOT / "SKILL.md"))
        self.assertEqual(rep["measure_roi_git_blob_sha1"], _blob(ROOT / "scripts" / "measure_roi.py"))
        self.assertEqual(rep["tool"]["version"], cc.TOOL_VERSION)
        self.assertIn("numpy", rep["packages"]); self.assertIn("Pillow", rep["packages"])

    def test_default_output_is_at_most_two_lines_and_shows_identity(self):
        code, out = run([])
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertLessEqual(len(lines), 2)
        self.assertIn(cc.environment_report()["tool"]["git_blob_sha1"][:12], out)
        self.assertIn("SKILL.md", out)

    def test_fcp_style_16bit_srgb_png_is_called_original_export(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "frame.png"
            data = _png(p, 16, 6, srgb=True)
            rep = cc.file_report(p)
            self.assertEqual(rep["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(rep["bytes"], len(data))
            self.assertEqual((rep["format"], rep["bits_per_channel"], rep["channels"]), ("PNG", 16, "RGBA"))
            self.assertEqual(rep["png_srgb_chunk"], "perceptual")
            self.assertEqual(rep["verdict"], "16bit_srgb_png")

    def test_8bit_png_without_srgb_is_flagged_as_possible_reencoded_copy(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "frame.png"
            _png(p, 8, 2, srgb=False)
            rep = cc.file_report(p)
            self.assertEqual((rep["bits_per_channel"], rep["png_srgb_chunk"]), (8, None))
            self.assertEqual(rep["verdict"], "8bit_no_srgb_possible_reencoded_copy")
            code, out = run([str(p)])
            self.assertEqual(code, 0)
            self.assertLessEqual(len(out.strip().splitlines()), 2)
            self.assertIn("copy", out)

    def test_non_png_is_reported_without_guessing_bit_depth(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.jpg"; p.write_bytes(b"\xff\xd8\xff\xe0" + b"\x00" * 20)
            rep = cc.file_report(p)
            self.assertEqual(rep["format"], "JPEG")
            self.assertIsNone(rep["bits_per_channel"])
            self.assertEqual(rep["verdict"], "not_png_bit_depth_unknown")

    def test_json_flag_and_missing_file(self):
        code, out = run(["--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["tool"]["script"], "scripts/capability_check.py")
        code, out = run(["/nonexistent/frame.png"])
        self.assertEqual(code, 2)
        self.assertIn("error:", out)

    def test_standard_library_only(self):
        src = (ROOT / "scripts" / "capability_check.py").read_text()
        for mod in ("numpy", "PIL"):
            self.assertNotIn(f"import {mod}", src); self.assertNotIn(f"from {mod}", src)


class ProductIsNeutral(unittest.TestCase):
    """The skill must not depend on one person's computer or on one model."""
    BANNED = ("/Users/", "/home/", "C:\\Users")

    def product_files(self):
        files = [ROOT / "SKILL.md", ROOT / "README.md"]
        files += sorted((ROOT / "references").rglob("*.md")) + sorted((ROOT / "scripts").glob("*.py"))
        files += sorted((ROOT / "docs").glob("*.md"))
        return files

    def test_no_personal_paths(self):
        for f in self.product_files():
            text = f.read_text(encoding="utf-8")
            for word in self.BANNED:
                self.assertNotIn(word, text, f"{f.relative_to(ROOT)} mentions {word}")

    def test_skill_starts_with_capability_check_not_model_names(self):
        s = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        head = s.split("## Routing")[0]
        self.assertIn("Capability check", head)
        self.assertIn("scripts/capability_check.py", head)
        self.assertIn("printed output", head)
        for name in ("ChatGPT", "Claude", "Codex", "Gemini"):
            self.assertNotIn(name, s)

    def test_frontmatter_follows_agent_skills_format(self):
        s = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(s.startswith("---\n"))
        fm = s.split("---\n")[1]
        fields = dict(l.split(": ", 1) for l in fm.strip().splitlines())
        self.assertRegex(fields["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(fields["name"]), 64)
        self.assertLessEqual(len(fields["description"]), 1024)
