"""Optional native-resolution context views for professional *human/AI* inspection.

Does not detect defects, alter source media, compute source-video IRE or perform grading.
A crop is evidence of visible pixels only; never a certified view of source signal.
"""
from __future__ import annotations
import argparse
import math
from pathlib import Path
import re
import sys
from typing import Mapping
from PIL import Image, ImageOps, UnidentifiedImageError

_LABEL = re.compile(r"^[a-zA-Z][a-zA-Z0-9_-]{0,31}$")


def _valid_box(box: tuple[int, int, int, int], size: tuple[int, int]) -> None:
    if len(box) != 4 or any(not isinstance(v, int) for v in box):
        raise ValueError("ROI must be four integer pixel coordinates")
    x1, y1, x2, y2 = box
    width, height = size
    if not (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
        raise ValueError("ROI is empty or outside the original image")


def parse_roi(text: str, size: tuple[int, int]) -> tuple[str, tuple[int, int, int, int]]:
    """Parse a *named* ROI in source-pixel coordinates: face=10,20,100,200."""
    if "=" not in text:
        raise ValueError("Expected label=x1,y1,x2,y2")
    label, coords = text.split("=", 1)
    if not _LABEL.fullmatch(label):
        raise ValueError("Invalid ROI label")
    parts = coords.split(",")
    if len(parts) != 4 or any(not re.fullmatch(r"\d+", s) for s in parts):
        raise ValueError("Expected four non-negative integer coordinates")
    box = tuple(int(s) for s in parts)
    _valid_box(box, size)
    return label, box


def extract_views(image: Image.Image,
                  regions: Mapping[str, tuple[int, int, int, int]],
                  margin: float = 0.25) -> dict[str, dict[str, Image.Image]]:
    """Return crop and surrounding-context crop; native pixels, no resizing.

    The *caller* should also inspect the unaltered full frame. Cropping is not
    proof of a defect and removes contextual cues, so retain both views.
    """
    if not math.isfinite(margin) or not (0 <= margin <= 2):
        raise ValueError("margin must be finite in [0,2]")
    if not (1 <= len(regions) <= 4):
        raise ValueError("Select 1–4 consequential regions, not an exhaustive grid")
    w, h = image.size
    out: dict[str, dict[str, Image.Image]] = {}
    for label, box in regions.items():
        if not _LABEL.fullmatch(label):
            raise ValueError("Invalid ROI label")
        _valid_box(box, (w, h))
        x1, y1, x2, y2 = box
        dx = math.ceil((x2 - x1) * margin)
        dy = math.ceil((y2 - y1) * margin)
        context = (max(0, x1-dx), max(0, y1-dy), min(w, x2+dx), min(h, y2+dy))
        out[label] = {"region": image.crop(box), "context": image.crop(context)}
    return out


def _upright(im: Image.Image) -> Image.Image:
    """Displayed orientation, the same coordinate system as measure_roi."""
    if im.mode == "CMYK":
        raise ValueError("CMYK image is not supported (no colour-managed conversion); export an RGB frame")
    return ImageOps.exif_transpose(im)


def oriented_size(source: Path) -> tuple[int, int]:
    """Image size after EXIF orientation; ROI coordinates refer to this size."""
    with Image.open(source) as im:
        return _upright(im).size


def export_views(source: Path,
                 regions: Mapping[str, tuple[int, int, int, int]],
                 output_dir: Path,
                 margin: float = 0.25) -> list[Path]:
    """Save opt-in derivative PNG crops, never overwrite source/existing output.

    No external transfer. Use isolated output directories; cleanup is caller-owned.
    Coordinates and all saved views use the EXIF-applied (displayed) orientation.
    """
    source, output_dir = Path(source), Path(output_dir)
    with Image.open(source) as original:
        icc = original.info.get("icc_profile")
        im = _upright(original)
        im.load()
        crops = extract_views(im, regions, margin)
        dest = [output_dir / "global_view.png"]
        for label in crops:
            dest.extend([output_dir / f"{label}_region.png", output_dir / f"{label}_context.png"])
        resolved_source = source.resolve()
        if any(p.resolve() == resolved_source for p in dest):
            raise ValueError("Source file would be overwritten")
        for p in dest:
            if p.exists():
                raise FileExistsError(f"Derived output already exists: {p}")
        output_dir.mkdir(parents=True, exist_ok=True)
        save_opts = {"icc_profile": icc} if icc else {}
        im.save(dest[0], format="PNG", **save_opts)
        k = 1
        for pair in crops.values():
            pair["region"].save(dest[k], format="PNG", **save_opts)
            pair["context"].save(dest[k+1], format="PNG", **save_opts)
            k += 2
    return dest


def main(argv: list[str] | None = None) -> int:
    parser=argparse.ArgumentParser(description="Create unchanged-pixel local and contextual views; no grading.")
    parser.add_argument("image", type=Path)
    parser.add_argument("--roi", action="append", required=True,
                        help="name=x1,y1,x2,y2 in displayed (EXIF-applied) pixels; 1–4 regions")
    parser.add_argument("--margin", type=float, default=0.25, help="fractional contextual margin [0,2]")
    parser.add_argument("--output-dir", type=Path, required=True)
    args=parser.parse_args(argv)
    try:
        size=oriented_size(args.image)
        regions={}
        for spec in args.roi:
            label, box=parse_roi(spec,size)
            if label in regions:
                parser.error(f"Duplicate ROI label: {label}")
            regions[label]=box
        paths=export_views(args.image, regions, args.output_dir, args.margin)
    except (ValueError, OSError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        print(f"region_views: error: {exc}", file=sys.stderr)
        return 2
    for p in paths:
        print(p)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
