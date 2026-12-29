"""Regression gates for input handling and provenance.

Synthetic files only. These check what the tools read and report, not artistic judgment.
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

import numpy as np
from PIL import Image, ImageCms

from scripts import measure_roi, region_views
from scripts.measure_roi import analyze_pixels, parse_roi
from scripts.scope_context import classify_scope


def run_cli(module, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = module.main(argv)
        except SystemExit as exc:  # argparse usage errors
            rc = exc.code
    return rc, out.getvalue(), err.getvalue()


def write_png16(path, values, color_type, channels):
    """Hand-written 16-bit PNG (2x2): Pillow cannot write 48/64-bit RGB(A) itself."""
    w = h = 2
    raw = b"".join(b"\x00" + struct.pack(">" + "H" * channels, *values) * w for _ in range(h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n"
                           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 16, color_type, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class InputSafetyTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    # F2 — high bit depth must be refused before any 8-bit conversion
    def test_16bit_grayscale_is_refused_not_measured_as_white(self):
        path = self.dir / "g16.png"
        Image.fromarray(np.full((4, 4), 32768, np.uint16)).save(path)
        rc, out, err = run_cli(measure_roi, [str(path), "--mode", "source_frame",
                                             "--transfer", "rec709", "--color-space", "bt709"])
        self.assertEqual(rc, 2)
        self.assertEqual(out, "")
        self.assertIn("16-bit", err)
        self.assertNotIn("Traceback", err)

    # FCP "Save Current Frame" PNGs are 16-bit RGBA. They are measured
    # after a disclosed 16->8 reduction (high byte), never refused or hidden.
    def test_48bit_rgb_png_is_measured_with_disclosed_reduction(self):
        path = self.dir / "rgb48.png"
        write_png16(path, (0x7FFF, 0x80FF, 0xFFFE), color_type=2, channels=3)
        rc, out, err = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        self.assertEqual(rc, 0, err)
        j = json.loads(out)
        self.assertEqual(j["channel_median_8bit"], {"R": 127, "G": 128, "B": 255})
        self.assertEqual(j["input"]["source_bits_per_channel"], 16)
        self.assertEqual(j["input"]["bit_depth_reduction"], "16-to-8 high byte (v >> 8)")
        self.assertTrue(any("16-bit" in w for w in j["warnings"]))

    def test_64bit_rgba_png_like_fcp_export_is_measured(self):
        path = self.dir / "rgba64.png"
        write_png16(path, (0x8080, 0x80FF, 0x8000, 0xFFFF), color_type=6, channels=4)
        rc, out, err = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        self.assertEqual(rc, 0, err)
        j = json.loads(out)
        self.assertEqual(j["channel_median_8bit"], {"R": 128, "G": 128, "B": 128})
        self.assertEqual(j["alpha_excluded_fraction"], 0.0)
        self.assertEqual(j["input"]["source_bits_per_channel"], 16)

    def test_8bit_input_reports_no_reduction(self):
        path = self.dir / "rgb8.png"
        Image.fromarray(np.full((2, 2, 3), 9, np.uint8)).save(path)
        _, out, _ = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        j = json.loads(out)
        self.assertEqual(j["input"]["source_bits_per_channel"], 8)
        self.assertIsNone(j["input"]["bit_depth_reduction"])

    def test_png_srgb_chunk_is_reported(self):
        path = self.dir / "srgb.png"
        Image.fromarray(np.full((2, 2, 3), 9, np.uint8)).save(path)
        data = path.read_bytes()
        chunk = struct.pack(">I", 1) + b"sRGB" + b"\x00" + struct.pack(">I", zlib.crc32(b"sRGB\x00") & 0xFFFFFFFF)
        path.write_bytes(data[:33] + chunk + data[33:])  # after IHDR
        rc, out, err = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["input"]["png_srgb_chunk"], "perceptual")

    def test_float_array_is_refused_by_analyze_pixels(self):
        with self.assertRaises(ValueError):
            analyze_pixels(np.full((2, 2, 3), 0.5, np.float32), mode="screenshot")

    # F1 — non-opaque pixels are excluded and counted
    def test_transparent_pixels_are_excluded_and_reported(self):
        a = np.zeros((4, 4, 4), np.uint8)
        a[:, :2] = [200, 100, 50, 255]
        a[:, 2:] = [0, 0, 0, 0]
        path = self.dir / "rgba.png"
        Image.fromarray(a, "RGBA").save(path)
        rc, out, err = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        self.assertEqual(rc, 0, err)
        j = json.loads(out)
        self.assertEqual(j["channel_mean_8bit"], {"R": 200.0, "G": 100.0, "B": 50.0})
        self.assertEqual(j["near_code_black_fraction"], 0.0)
        self.assertEqual(j["alpha_excluded_fraction"], 0.5)
        self.assertEqual(j["measured_pixel_count"], 8)
        self.assertEqual(j["input"]["source_mode"], "RGBA")

    def test_partially_transparent_pixels_are_also_excluded(self):
        a = np.zeros((2, 2, 4), np.uint8)
        a[0] = [100, 100, 100, 255]
        a[1] = [0, 0, 0, 128]  # e.g. a macOS window shadow; visible colour depends on backdrop
        out = analyze_pixels(a[..., :3], alpha=a[..., 3], mode="screenshot")
        self.assertEqual(out["channel_mean_8bit"], {"R": 100.0, "G": 100.0, "B": 100.0})
        self.assertEqual(out["alpha_excluded_fraction"], 0.5)

    def test_fully_transparent_roi_is_refused(self):
        a = np.zeros((2, 2, 4), np.uint8)
        with self.assertRaises(ValueError):
            analyze_pixels(a[..., :3], alpha=a[..., 3], mode="screenshot")

    def test_palette_transparency_is_honoured(self):
        p = Image.new("P", (2, 1))
        p.putpalette([255, 0, 0, 0, 0, 255] + [0] * 762)
        p.putpixel((0, 0), 0)
        p.putpixel((1, 0), 1)
        p.info["transparency"] = 1
        path = self.dir / "pal.png"
        p.save(path, transparency=1)
        rc, out, err = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        self.assertEqual(rc, 0, err)
        j = json.loads(out)
        self.assertEqual(j["channel_mean_8bit"], {"R": 255.0, "G": 0.0, "B": 0.0})
        self.assertEqual(j["alpha_excluded_fraction"], 0.5)

    def test_opaque_rgb_reports_zero_alpha_exclusion(self):
        path = self.dir / "rgb.png"
        Image.fromarray(np.full((2, 2, 3), 77, np.uint8)).save(path)
        rc, out, _ = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["alpha_excluded_fraction"], 0.0)

    # F6 — CMYK is refused clearly by both tools
    def test_cmyk_is_refused_by_measure_roi(self):
        path = self.dir / "cmyk.jpg"
        Image.new("CMYK", (8, 8), (0, 128, 128, 0)).save(path)
        rc, out, err = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        self.assertEqual(rc, 2)
        self.assertIn("CMYK", err)

    def test_cmyk_is_refused_by_region_views_without_files(self):
        path = self.dir / "cmyk.jpg"
        Image.new("CMYK", (8, 8), (0, 128, 128, 0)).save(path)
        out_dir = self.dir / "views"
        with self.assertRaises(ValueError):
            region_views.export_views(path, {"a": (0, 0, 4, 4)}, out_dir)
        self.assertFalse(out_dir.exists())


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    # D1 — the output identifies the exact script that produced it
    def test_tool_block_carries_own_git_blob_sha1(self):
        path = self.dir / "rgb.png"
        Image.fromarray(np.full((2, 2, 3), 10, np.uint8)).save(path)
        rc, out, _ = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        self.assertEqual(rc, 0)
        tool = json.loads(out)["tool"]
        data = Path(measure_roi.__file__).read_bytes()
        expected = hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()
        self.assertEqual(tool["script"], "scripts/measure_roi.py")
        self.assertEqual(tool["git_blob_sha1"], expected)
        self.assertEqual(tool["version"], "0.4.2-beta.1")

    # F3 — an embedded ICC profile is reported, never silently assumed away or applied
    def test_embedded_icc_profile_is_reported_and_not_applied(self):
        icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        description = ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(icc))).strip()
        path = self.dir / "icc.png"
        Image.fromarray(np.full((2, 2, 3), [200, 120, 90], np.uint8)).save(path, icc_profile=icc)
        rc, out, err = run_cli(measure_roi, [str(path), "--mode", "source_frame",
                                             "--transfer", "rec709", "--color-space", "bt709"])
        self.assertEqual(rc, 0, err)
        j = json.loads(out)
        self.assertEqual(j["input"]["icc_profile_description"], description)
        self.assertEqual(j["channel_median_8bit"], {"R": 200, "G": 120, "B": 90})
        self.assertTrue(any("ICC" in w for w in j["warnings"]))

    def test_missing_icc_profile_is_reported_as_none(self):
        path = self.dir / "plain.png"
        Image.fromarray(np.full((2, 2, 3), 5, np.uint8)).save(path)
        _, out, _ = run_cli(measure_roi, [str(path), "--mode", "screenshot"])
        j = json.loads(out)
        self.assertEqual(j["input"]["icc_profile_description"], "none")
        self.assertEqual(j["input"]["source_format"], "PNG")
        self.assertFalse(j["input"]["exif_orientation_applied"])

    # F4 — both tools use the displayed (EXIF-applied) coordinate system
    def _rotated_png(self):
        img = np.zeros((4, 6, 3), np.uint8)
        img[:, :3] = [255, 0, 0]
        img[:, 3:] = [0, 0, 255]
        exif = Image.Exif()
        exif[0x0112] = 6
        path = self.dir / "rot.png"
        Image.fromarray(img).save(path, exif=exif.tobytes())
        return path

    def test_measure_roi_reports_orientation(self):
        path = self._rotated_png()
        rc, out, err = run_cli(measure_roi, [str(path), "--mode", "screenshot", "--roi", "0,0,4,3"])
        self.assertEqual(rc, 0, err)
        j = json.loads(out)
        self.assertEqual(j["input_size_px"], [4, 6])
        self.assertTrue(j["input"]["exif_orientation_applied"])
        self.assertEqual(j["input"]["exif_orientation_tag"], 6)
        self.assertEqual(j["channel_mean_8bit"], {"R": 255.0, "G": 0.0, "B": 0.0})

    def test_region_views_uses_same_coordinates_as_measure_roi(self):
        path = self._rotated_png()
        _, out, _ = run_cli(measure_roi, [str(path), "--mode", "screenshot", "--roi", "0,0,4,3"])
        expected = np.array(list(json.loads(out)["channel_mean_8bit"].values()))
        self.assertEqual(region_views.oriented_size(path), (4, 6))
        paths = region_views.export_views(path, {"top": (0, 0, 4, 3)}, self.dir / "views", margin=0)
        with Image.open(paths[0]) as g:
            self.assertEqual(g.size, (4, 6))
        with Image.open(paths[1]) as r:
            got = np.asarray(r.convert("RGB")).reshape(-1, 3).mean(0)
        np.testing.assert_array_equal(got, expected)

    def test_region_views_cli_accepts_displayed_size_roi(self):
        path = self._rotated_png()
        rc, out, err = run_cli(region_views, [str(path), "--roi", "x=0,0,4,6",
                                              "--output-dir", str(self.dir / "v")])
        self.assertEqual(rc, 0, err)
        self.assertIn("global_view.png", out)


class CliErrorTests(unittest.TestCase):
    # F5 — expected errors give a short message and exit 2, not a traceback
    def test_source_frame_without_transfer_is_a_clean_error(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "x.png"
            Image.fromarray(np.zeros((2, 2, 3), np.uint8)).save(path)
            rc, out, err = run_cli(measure_roi, [str(path), "--mode", "source_frame"])
        self.assertEqual(rc, 2)
        self.assertNotIn("Traceback", err)
        self.assertIn("error:", err)

    def test_missing_file_is_a_clean_error(self):
        for module, argv in [(measure_roi, ["/nonexistent/x.png", "--mode", "screenshot"]),
                             (region_views, ["/nonexistent/x.png", "--roi", "a=0,0,1,1", "--output-dir", "/nonexistent/o"])]:
            with self.subTest(module=module.__name__):
                rc, _, err = run_cli(module, argv)
                self.assertEqual(rc, 2)
                self.assertNotIn("Traceback", err)

    def test_parse_roi_rejects_underscores_and_signs(self):
        for bad in ["1_0,0,20,20", "+0,0,20,20", "0,0,-1,20", "0,0,2.5,3"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_roi(bad, (30, 30))
        self.assertEqual(parse_roi(" 1, 2 ,4,6", (8, 10)), (1, 2, 4, 6))


class ScopeContextTests(unittest.TestCase):
    # F7 (bounded) — component waveform modes need a known transfer; PQ chroma/YCbCr are IRE-only in FCP
    def test_fcp_rgb_parade_with_unknown_transfer_needs_context(self):
        s = classify_scope("fcp", "waveform", "rgb parade", "unknown", "ire", "11.1.1")
        self.assertEqual(s["status"], "NEEDS_CONTEXT")

    def test_fcp_pq_chroma_requires_ire(self):
        s = classify_scope("fcp", "waveform", "chroma", "pq", "nits", "11.1.1")
        self.assertEqual(s["status"], "CONTEXT_CONFLICT")
        s = classify_scope("fcp", "waveform", "ycbcr parade", "pq", "ire", "11.1.1")
        self.assertEqual(s["status"], "INTERPRETABLE")

    def test_fcp_rec709_rgb_parade_still_interpretable(self):
        s = classify_scope("fcp", "waveform", "rgb parade", "rec709", "ire", "11.1.1")
        self.assertEqual(s["status"], "INTERPRETABLE")


if __name__ == "__main__":
    unittest.main()
