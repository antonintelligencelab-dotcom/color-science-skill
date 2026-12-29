"""Synthetic behavioral gates for read-only pixel diagnostics.

These validate calculations, provenance and abstention — not artistic quality.
"""
import unittest
import numpy as np
from scripts.measure_roi import analyze_pixels, parse_roi


class MeasurementTests(unittest.TestCase):
    def test_gray_patch_luma_is_channel_value(self):
        img = np.full((4, 4, 3), 128, dtype=np.uint8)
        out = analyze_pixels(img, mode="source_frame", transfer="rec709", color_space="bt709")
        self.assertAlmostEqual(out["luma_yprime_bt709"]["median"], 128 / 255, places=5)
        self.assertEqual(out["channel_median_8bit"], {"R":128,"G":128,"B":128})

    def test_red_pixels_are_not_called_white_balance_error(self):
        img = np.full((10, 10, 3), [200, 40, 30], dtype=np.uint8)
        out = analyze_pixels(img, mode="source_frame", transfer="rec709", color_space="bt709")
        self.assertNotIn("white_balance_error", out)
        self.assertNotIn("recommended_correction", out)
        self.assertGreater(out["channel_mean_8bit"]["R"], out["channel_mean_8bit"]["G"])

    def test_black_intent_does_not_trigger_auto_lightening(self):
        out = analyze_pixels(np.zeros((4, 4, 3), np.uint8), mode="source_frame", transfer="rec709",color_space="bt709")
        self.assertEqual(out["luma_yprime_bt709"]["median"],0)
        self.assertNotIn("underexposed", str(out).lower())
        self.assertNotIn("0.45", str(out))

    def test_screenshot_has_strict_provenance(self):
        out=analyze_pixels(np.full((2,2,3),100,np.uint8), mode="screenshot")
        self.assertIsNone(out["luma_yprime_bt709"])
        self.assertEqual(out["provenance"],"screenshot_pixels_only")
        self.assertIn("not",out["limitations"].lower())

    def test_unknown_source_transfer_refuses_photometric_interpretation(self):
        with self.assertRaises(ValueError):
            analyze_pixels(np.zeros((3,3,3),np.uint8),mode="source_frame",transfer="unknown",color_space="bt709")

    def test_roi_parse_bounds(self):
        self.assertEqual(parse_roi("1,2,4,6",(8,10)),(1,2,4,6))
        with self.assertRaises(ValueError): parse_roi("0,0,9,6",(8,10))
        with self.assertRaises(ValueError): parse_roi("2,2,2,5",(8,10))

    def test_white_code_values_not_conclusive_source_clipping(self):
        out=analyze_pixels(np.full((3,3,3),255,np.uint8),mode="source_frame",transfer="rec709",color_space="bt709")
        self.assertEqual(out["near_code_white_fraction"],1.0)
        self.assertIn("not prove",out["limitations"].lower())


if __name__=='__main__':unittest.main()
