"""Conservative NLE scope context preflight; no screenshot reading/OCR."""
from __future__ import annotations
import argparse
import json


def classify_scope(program: str, scope: str, mode: str, transfer: str,
                   units: str | None, version: str | None,
                   *, clamp: bool = False) -> dict:
    p = (program or "").lower().strip()
    s = (scope or "").lower().strip()
    m = (mode or "").lower().strip()
    t = (transfer or "unknown").lower().strip()
    u = (units or "").lower().strip()
    if p not in ("fcp", "resolve", "premiere"):
        raise ValueError("expected program fcp, resolve or premiere")
    info = {"program": p, "version": version or None,
            "version_status": "VERIFIED_BY_USER" if version else "UNVERIFIED",
            "scope": s, "mode": m, "transfer": t, "units": u or None,
            "quantity": "unknown", "status": "NEEDS_CONTEXT", "limitations": ""}
    if p == "fcp" and s == "waveform":
        if t == "pq" and m == "luma":
            info.update(status="CONTEXT_CONFLICT", limitations="FCP PQ uses Luminance (not Luma); inspect app mode and project color space.")
        elif t == "pq" and m == "luminance" and u == "nits":
            info.update(status="INTERPRETABLE", quantity="HDR display luminance")
        elif t in ("rec709", "hlg", "rec2020") and m == "luma" and u in ("ire", "mv"):
            info.update(status="INTERPRETABLE", quantity="nonlinear luma Y-prime")
        elif t == "pq" and m in ("chroma", "ycbcr parade") and u and u != "ire":
            info.update(status="CONTEXT_CONFLICT", limitations="FCP PQ Chroma and Y'CbCr Parade use IRE only; inspect scope units.")
        elif m in ("rgb parade", "rgb overlay", "chroma", "ycbcr parade") and u and t != "unknown":
            info.update(status="INTERPRETABLE", quantity="displayed scope signal components")
    elif p == "resolve" and u and s in ("waveform", "parade", "vectorscope", "histogram"):
        info.update(status="INTERPRETABLE", quantity="displayed Resolve scope; verify scale and color management")
    elif p == "premiere" and u and s in ("waveform", "parade", "vectorscope", "histogram"):
        info.update(status="INTERPRETABLE", quantity="displayed Lumetri scope; verify processing/output space")
    elif p == "fcp" and s in ("vectorscope", "histogram") and u:
        info.update(status="INTERPRETABLE", quantity="displayed scope; no direct absolute exposure claim")
    if p == "premiere" and clamp:
        info["limitations"] += " Clamp Signal changes scope display only; media and exports are not clamped by this setting."
    if info["status"] == "NEEDS_CONTEXT" and not info["limitations"]:
        info["limitations"] = "Mode, transfer, units, or version may be missing; do not invent readouts."
    return info


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--program", required=True, choices=("fcp", "resolve", "premiere"))
    parser.add_argument("--scope", required=True)
    parser.add_argument("--mode", required=True)
    parser.add_argument("--transfer", default="unknown")
    parser.add_argument("--units")
    parser.add_argument("--version")
    parser.add_argument("--clamp", action="store_true")
    args = parser.parse_args(argv)
    print(json.dumps(classify_scope(args.program, args.scope, args.mode, args.transfer,
                                    args.units, args.version, clamp=args.clamp), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
