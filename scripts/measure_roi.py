"""Read-only regional pixel statistics with explicitly limited provenance.

No automatic white balance, scene diagnosis, skin classification or LUT fitting.
Numbers refer to supplied *pixels*, not camera scene light or NLE scopes.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import numpy as np
from PIL import Image, ImageCms, ImageOps, UnidentifiedImageError


KNOWN_SOURCE = ("rec709", "bt709")
TOOL_VERSION = "0.4.2-beta.1"
_ALPHA_MODES = ("RGBA", "LA", "PA", "RGBa", "La")
_HIGH_DEPTH_RAWMODE = re.compile(r";(16|32)")
# 16-bit RGB/RGBA (e.g. FCP "Save Current Frame" PNG) is decoded by Pillow to 8-bit by
# keeping the high byte; this is disclosed in the output, never hidden.
_REDUCIBLE_16BIT_MODES = ("RGB", "RGBA")


def tool_identity() -> dict:
    """Identify the exact file that ran: git blob SHA-1 of this script, computed now."""
    data = Path(__file__).read_bytes()
    blob = hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()
    return {"script": "scripts/measure_roi.py", "version": TOOL_VERSION, "git_blob_sha1": blob}


def _tile_rawmodes(img: Image.Image) -> list[str]:
    out = []
    for tile in getattr(img, "tile", None) or []:
        args = tile[3] if len(tile) > 3 else None
        raw = args if isinstance(args, str) else (args[0] if isinstance(args, tuple) and args and isinstance(args[0], str) else "")
        out.append(raw or "")
    return out


def _is_reduced_16bit(img: Image.Image) -> bool:
    return img.mode in _REDUCIBLE_16BIT_MODES and any(";16" in r for r in _tile_rawmodes(img))


def _unsupported_reason(img: Image.Image) -> str | None:
    """Call right after Image.open, before load/convert: tile rawmodes reveal 16-bit PNG/TIFF."""
    if img.mode in ("I", "F") or img.mode.startswith("I;16"):
        return (f"16-bit/32-bit grayscale or float image (mode {img.mode}) is not supported; "
                "export an RGB frame (8- or 16-bit)")
    for raw in _tile_rawmodes(img):
        if _HIGH_DEPTH_RAWMODE.search(raw) and not (";16" in raw and img.mode in _REDUCIBLE_16BIT_MODES):
            return f"high bit depth image (stored as {raw}, mode {img.mode}) is not supported; export an RGB frame"
    if img.mode == "CMYK":
        return "CMYK image is not supported (no colour-managed conversion); export an 8-bit RGB frame"
    return None


def _icc_description(info: dict) -> str:
    icc = info.get("icc_profile")
    if not icc:
        return "none"
    try:
        return ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(icc))).strip() or "unnamed"
    except Exception:  # damaged or exotic profile: report, do not guess
        return "unreadable"


def load_pixels(path: Path) -> tuple[np.ndarray, np.ndarray | None, dict]:
    """Open an image for measurement in displayed (EXIF-applied) orientation.

    Returns uint8 RGB codes, uint8 alpha (or None) and input provenance. Refuses
    inputs that cannot be represented as 8-bit RGB codes without silent loss.
    Nothing is colour-converted: an embedded ICC profile is reported, not applied.
    """
    with Image.open(path) as original:
        reason = _unsupported_reason(original)
        if reason:
            raise ValueError(reason)
        source_mode, source_format = original.mode, original.format
        reduced = _is_reduced_16bit(original)
        srgb = original.info.get("srgb")
        icc = _icc_description(original.info)
        orientation = original.getexif().get(0x0112)
        upright = ImageOps.exif_transpose(original)
        has_alpha = (source_mode in _ALPHA_MODES
                     or (source_mode in ("P", "L", "RGB") and "transparency" in original.info))
        if has_alpha:
            rgba = np.asarray(upright.convert("RGBA"))
            rgb, alpha = rgba[..., :3], rgba[..., 3]
        else:
            rgb, alpha = np.asarray(upright.convert("RGB")), None
    provenance = {
        "source_format": source_format,
        "source_mode": source_mode,
        "icc_profile_description": icc,
        "icc_profile_applied": False,
        "png_srgb_chunk": (None if srgb is None else
                           {0: "perceptual", 1: "relative_colorimetric", 2: "saturation",
                            3: "absolute_colorimetric"}.get(srgb, str(srgb))),
        "source_bits_per_channel": 16 if reduced else 8,
        "bit_depth_reduction": "16-to-8 high byte (v >> 8)" if reduced else None,
        "exif_orientation_tag": orientation,
        "exif_orientation_applied": orientation in (2, 3, 4, 5, 6, 7, 8),
    }
    return rgb, alpha, provenance


def parse_roi(spec: str, size: tuple[int, int]) -> tuple[int, int, int, int]:
    """Parse x0,y0,x1,y1 coordinates (right/bottom exclusive)."""
    parts = [part.strip() for part in spec.split(",")]
    if len(parts) != 4 or not all(re.fullmatch(r"\d+", part) for part in parts):
        raise ValueError("ROI must use four non-negative integer pixel coordinates x0,y0,x1,y1")
    coords = tuple(int(part) for part in parts)
    w, h = size
    if len(coords) != 4 or not (0 <= coords[0] < coords[2] <= w and 0 <= coords[1] < coords[3] <= h):
        raise ValueError("ROI outside image, empty, or malformed; use x0,y0,x1,y1")
    return coords


def analyze_pixels(
    pixels: np.ndarray,
    *,
    mode: str,
    transfer: str = "unknown",
    color_space: str = "unknown",
    roi: tuple[int, int, int, int] | None = None,
    alpha: np.ndarray | None = None,
) -> dict:
    """Describe 8-bit RGB pixel codes; not a creative or photometric judgment.

    Source mode requires user-supplied, verified Rec.709 RGB encoding.  For
    all other inputs, use screenshot mode and inspect source scopes separately.
    If ``alpha`` is given, only fully opaque pixels (alpha 255) are measured: the
    visible colour of a partly transparent pixel depends on an unknown backdrop.
    """
    if mode not in ("source_frame", "screenshot"):
        raise ValueError("mode must be source_frame or screenshot")
    if mode == "source_frame" and (transfer.lower(), color_space.lower()) != KNOWN_SOURCE:
        raise ValueError("source analysis requires verified transfer=rec709 and color_space=bt709; do not guess")
    arr = np.asarray(pixels)
    if arr.ndim != 3 or arr.shape[2] != 3 or arr.dtype != np.uint8:
        raise ValueError("only uint8 RGB images are supported in v0.1")
    height, width, _ = arr.shape
    full_size = (width, height)
    if roi is None:
        roi = (0, 0, width, height)
    x0, y0, x1, y1 = roi
    if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
        raise ValueError("ROI must be a nonempty rectangle contained in the image")
    data = arr[y0:y1, x0:x1, :].reshape(-1, 3)
    total = data.shape[0]
    if alpha is not None:
        a = np.asarray(alpha)
        if a.shape != arr.shape[:2] or a.dtype != np.uint8:
            raise ValueError("alpha must be a uint8 plane matching the image")
        opaque = a[y0:y1, x0:x1].reshape(-1) == 255
        data = data[opaque]
        if data.shape[0] == 0:
            raise ValueError("ROI contains no fully opaque pixels; nothing to measure")
    excluded = round(1 - data.shape[0] / total, 6)
    f = data.astype(np.float64) / 255.0
    # The Y' coefficients are for BT.709 *non-linear encoded* RGB signals.
    # Y' is not relative scene luminance or absolute HDR luminance.
    yprime = f[:, 0] * 0.2126 + f[:, 1] * 0.7152 + f[:, 2] * 0.0722
    ystats = {"p05": round(float(np.quantile(yprime, .05)), 6),
              "median": round(float(np.quantile(yprime, .5)), 6),
              "p95": round(float(np.quantile(yprime, .95)), 6)}
    channels = dict(zip("RGB", [round(float(z), 3) for z in data.mean(axis=0)]))
    med = dict(zip("RGB", [int(z) for z in np.median(data, axis=0)]))
    screenshot = mode == "screenshot"
    return {
        "mode": mode,
        "provenance": "screenshot_pixels_only" if screenshot else "declared_rec709_source_frame_pixels",
        "input_size_px": [width, height], "roi_px": list(roi),
        "measured_pixel_count": int(data.shape[0]), "alpha_excluded_fraction": excluded,
        "transfer_declared": transfer if not screenshot else "not_verified_from_screenshot",
        "color_space_declared": color_space if not screenshot else "not_verified_from_screenshot",
        "channel_mean_8bit": channels, "channel_median_8bit": med,
        "luma_yprime_bt709": None if screenshot else ystats,
        "near_code_black_fraction": round(float(np.mean(np.all(data <= 1, axis=1))), 6),
        "near_code_white_fraction": round(float(np.mean(np.all(data >= 254, axis=1))), 6),
        "limitations": (
            "Screenshot pixels are not original video signal or NLE scope measurements; "
            "UI/display transforms, overlays and capture may change values."
            if screenshot else
            "Encoded-pixel statistics do not prove sensor clipping, recoverable detail, "
            "scene exposure or correct artistic look. No color management applied."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--mode", choices=("screenshot", "source_frame"), required=True)
    parser.add_argument("--transfer", default="unknown")
    parser.add_argument("--color-space", default="unknown")
    parser.add_argument("--roi", help="pixel box x0,y0,x1,y1; default entire image")
    args = parser.parse_args(argv)
    try:
        rgb, alpha, provenance = load_pixels(args.image)
        size = (rgb.shape[1], rgb.shape[0])
        roi = parse_roi(args.roi, size) if args.roi else None
        stats = analyze_pixels(rgb, mode=args.mode, transfer=args.transfer,
                               color_space=args.color_space, roi=roi, alpha=alpha)
    except (ValueError, OSError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        print(f"measure_roi: error: {exc}", file=sys.stderr)
        return 2
    warnings = []
    if provenance["icc_profile_description"] != "none":
        warnings.append(f"Embedded ICC profile '{provenance['icc_profile_description']}' was not applied; "
                        "values are stored codes. A declared transfer/colour space is not verified against it.")
    if provenance["bit_depth_reduction"]:
        warnings.append("16-bit source reduced to 8-bit codes by keeping the high byte (v >> 8); "
                        "values may differ by at most 1 code from round(v / 257).")
    if provenance["png_srgb_chunk"]:
        warnings.append("PNG declares sRGB (sRGB chunk); this is a file tag, not proof of the "
                        "project or video transfer. Values are not converted.")
    if provenance["exif_orientation_applied"]:
        warnings.append("EXIF orientation applied; ROI coordinates refer to the displayed (upright) image.")
    if stats["alpha_excluded_fraction"]:
        warnings.append("Pixels that are not fully opaque were excluded from all statistics.")
    stats["warnings"] = warnings
    stats["input"] = provenance
    stats["tool"] = tool_identity()
    stats["file_name"] = args.image.name
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
