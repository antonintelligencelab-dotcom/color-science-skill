"""Tests for optional crop views; these are not aesthetic model evaluations."""
import tempfile
from pathlib import Path
import unittest
import numpy as np
from PIL import Image
from scripts.region_views import parse_roi, extract_views, export_views

class RegionViewsTests(unittest.TestCase):
    def setUp(self):
        self.pixels = np.arange(8*10*3, dtype=np.uint8).reshape(8, 10, 3)
        self.image = Image.fromarray(self.pixels, 'RGB')

    def test_region_parse_and_bounds(self):
        self.assertEqual(parse_roi('face=2,1,5,6',(10,8)), ('face',(2,1,5,6)))
        for bad in ['face=2,1,11,6','face=-1,1,3,3','face=3,4,3,6',
                    'face=5,1,3,6','x/y=1,1,3,3','face=0,0,3,0','face:1,1,3,3']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_roi(bad,(10,8))

    def test_crops_preserve_native_pixels_and_modes(self):
        result=extract_views(self.image,{'face':(2,1,5,6)}, margin=0.25)
        cropped=result['face']['region']
        self.assertEqual(cropped.size,(3,5))
        self.assertEqual(cropped.mode,'RGB')
        np.testing.assert_array_equal(np.asarray(cropped), self.pixels[1:6,2:5])
        np.testing.assert_array_equal(np.asarray(self.image),self.pixels)

    def test_context_retains_surround_and_clamps(self):
        result=extract_views(self.image,{'corner':(0,0,3,2)}, margin=0.5)
        context=result['corner']['context']
        self.assertEqual(context.size,(5,3))
        np.testing.assert_array_equal(np.asarray(context),self.pixels[:3,:5])

    def test_invalid_margin_and_roi_do_not_succeed(self):
        for margin in [-.1,float('nan'),float('inf'),2.5]:
            with self.subTest(margin=margin), self.assertRaises(ValueError):
                extract_views(self.image,{'face':(1,1,2,2)},margin=margin)
        with self.assertRaises(ValueError):
            extract_views(self.image,{'face':(0,0,20,2)})

    def test_export_never_overwrites_source_or_prior_derived(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            source=folder/'face_region.png'
            self.image.save(source)
            original=source.read_bytes()
            output=folder/'views'
            paths=export_views(source,{'face':(2,1,5,6)},output,0.25)
            self.assertEqual(len(paths),3)
            self.assertTrue(all(p.exists() for p in paths))
            self.assertEqual(source.read_bytes(),original)
            with self.assertRaises(FileExistsError):
                export_views(source,{'face':(2,1,5,6)},output,0.25)

    def test_source_destination_collision_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            source=folder/'global_view.png'
            self.image.save(source)
            original=source.read_bytes()
            with self.assertRaises(ValueError):
                export_views(source,{'face':(2,1,5,6)},folder,0.25)
            self.assertEqual(source.read_bytes(), original)

if __name__=='__main__': unittest.main()
