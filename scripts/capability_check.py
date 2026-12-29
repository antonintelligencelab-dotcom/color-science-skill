"""Capability check for COLOR SCIENCE & CINEMATIC ANALYSIS. Standard library only.

Proves that code really ran (its printed output carries hashes computed at run time)
and inspects a received file: size, sha256, format, bit depth, PNG sRGB chunk.
Reads files only; writes nothing.

    python scripts/capability_check.py              # environment, 1 line
    python scripts/capability_check.py frame.png    # + the received file, 2 lines
    python scripts/capability_check.py --json [frame.png]
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import struct
import sys

TOOL_VERSION = "0.5.0-beta.1"
ROOT = Path(__file__).resolve().parents[1]
_PNG_SIG = b"\x89PNG\r\n\x1a\n"
_CHANNELS = {0: "GRAY", 2: "RGB", 3: "PALETTE", 4: "GRAY_ALPHA", 6: "RGBA"}
_SRGB_INTENT = {0: "perceptual", 1: "relative_colorimetric", 2: "saturation", 3: "absolute_colorimetric"}
_MAGIC = ((b"\xff\xd8\xff", "JPEG"), (b"II*\x00", "TIFF"), (b"MM\x00*", "TIFF"),
          (b"GIF8", "GIF"), (b"RIFF", "RIFF/WEBP"), (b"PK\x03\x04", "ZIP"))


def git_blob_sha1(path: Path) -> str | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def _version(dist: str) -> str | None:
    try:
        return importlib.metadata.version(dist)
    except importlib.metadata.PackageNotFoundError:
        return None


def environment_report() -> dict:
    return {
        "tool": {"script": "scripts/capability_check.py", "version": TOOL_VERSION,
                 "git_blob_sha1": git_blob_sha1(Path(__file__).resolve())},
        "skill_md_git_blob_sha1": git_blob_sha1(ROOT / "SKILL.md"),
        "measure_roi_git_blob_sha1": git_blob_sha1(ROOT / "scripts" / "measure_roi.py"),
        "python": platform.python_version(),
        "packages": {name: _version(name) for name in ("numpy", "Pillow")},
    }


def _png_info(data: bytes) -> dict:
    info = {"bits_per_channel": None, "channels": None, "png_srgb_chunk": None, "png_iccp_chunk": False}
    pos = len(_PNG_SIG)
    while pos + 8 <= len(data):
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR" and len(body) >= 10:
            info["bits_per_channel"], info["channels"] = body[8], _CHANNELS.get(body[9], str(body[9]))
        elif ctype == b"sRGB" and body:
            info["png_srgb_chunk"] = _SRGB_INTENT.get(body[0], str(body[0]))
        elif ctype == b"iCCP":
            info["png_iccp_chunk"] = True
        elif ctype in (b"IDAT", b"IEND"):
            break
        pos += 12 + length
    return info


def file_report(path: Path) -> dict:
    data = path.read_bytes()
    rep = {"name": path.name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    if data.startswith(_PNG_SIG):
        rep["format"] = "PNG"
        rep.update(_png_info(data))
        bits, srgb = rep["bits_per_channel"], rep["png_srgb_chunk"]
        if bits == 16 and srgb:
            rep["verdict"] = "16bit_srgb_png"
        elif bits == 8 and not srgb and not rep["png_iccp_chunk"]:
            rep["verdict"] = "8bit_no_srgb_possible_reencoded_copy"
        else:
            rep["verdict"] = f"{bits}bit_png"
    else:
        rep["format"] = next((name for magic, name in _MAGIC if data.startswith(magic)), "unknown")
        rep.update({"bits_per_channel": None, "channels": None, "png_srgb_chunk": None})
        rep["verdict"] = "not_png_bit_depth_unknown"
    return rep


_VERDICT_TEXT = {
    "16bit_srgb_png": "16-bit PNG with sRGB chunk, as a Final Cut Pro 'Save Current Frame' export",
    "8bit_no_srgb_possible_reencoded_copy": ("8-bit, no sRGB chunk: likely a re-encoded copy, not the "
                                             "original export; ask for the original file if a number matters"),
    "not_png_bit_depth_unknown": "not a PNG: bit depth not read by this check",
}


def _human(env: dict, rep: dict | None) -> str:
    pk = env["packages"]
    line = (f"capability_check {env['tool']['version']} ran: blob {env['tool']['git_blob_sha1'][:12]}; "
            f"Python {env['python']}, numpy {pk['numpy'] or 'MISSING'}, Pillow {pk['Pillow'] or 'MISSING'}; "
            f"SKILL.md blob {(env['skill_md_git_blob_sha1'] or 'NOT FOUND')[:12]}; "
            f"measure_roi blob {(env['measure_roi_git_blob_sha1'] or 'NOT FOUND')[:12]}")
    if rep:
        depth = f"{rep['bits_per_channel']}-bit {rep['channels']}" if rep["bits_per_channel"] else "depth unknown"
        note = _VERDICT_TEXT.get(rep["verdict"], rep["verdict"])
        line += (f"\nfile {rep['name']}: {rep['bytes']} bytes, sha256 {rep['sha256']}, {rep['format']} {depth}, "
                 f"sRGB chunk {rep['png_srgb_chunk'] or 'none'} -> {note}")
    return line


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", nargs="?", type=Path, help="received frame or file to inspect")
    parser.add_argument("--json", action="store_true", help="full machine-readable report")
    args = parser.parse_args(argv)
    env = environment_report()
    rep = None
    if args.file is not None:
        try:
            rep = file_report(args.file)
        except OSError as exc:
            print(f"error: cannot read {args.file}: {exc.strerror or exc}")
            return 2
    if args.json:
        print(json.dumps({**env, "file": rep}, indent=2, sort_keys=True))
    else:
        print(_human(env, rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
