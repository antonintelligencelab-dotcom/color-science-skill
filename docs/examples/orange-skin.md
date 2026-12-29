# Example: "should I cool his skin?"

![The frame with measured areas](../images/orange-skin.jpg)

**Frame.** A finished frame of the film, already graded by its authors. Film frame: *Tears of Steel*, (CC) Blender Foundation | mango.blender.org, CC BY 3.0.

**Request.** "This is a frame from my edit. His skin looks very orange to me. Should I cool it down? Measure his face and something that should be neutral."

**Runs.** Four with this question. Two Claude runs (Opus 5.6) and one Codex run (gpt-6-luna) answered `NO_CHANGE`; the other Codex run answered `VERIFY`: don't cool the whole frame, compare the skin with a known neutral surface first. Two of the four ran without measurements, because `numpy` was missing or no measurement was asked for. The answer below is the Claude run with measurements.

**What was edited.** Only file paths were shortened. The marks in the image were added afterwards.

---

**Short answer:** No, I wouldn't cool it. His face is warm, but so is everything around it, and the frame gives a believable reason for that.

**Capability check**
- **Image and code:** I can see the frame, and the measuring tool ran.
- **File:** 1814055 bytes, sha256 4127b6339e1b20ae7306a115cced5d610187e950eb6ff6fe69a80bcf9e1053be. It is 8-bit with no sRGB chunk, so it is probably a re-encoded copy, not the original export.

**Keep**
- The warm rim on his hair and cheek (frame right) matches the golden background, so the warmth reads as motivated light.
- Color separation survives. The strip at the right edge is still clearly blue, and some hair strands at frame left still look cool.
- The face isn't one flat orange. The cheek at frame left is redder and darker, and the one at frame right is lighter and more golden.

**Diagnosis**

R/B shows how far red sits above blue; 1.00 would be equal. Values are rounded here, with exact figures at the end.

| Area | Mean R / G / B | R/B |
|---|---|---|
| Cheek, frame left | 148 / 97 / 83 | 1.79 |
| Cheek, frame right | 187 / 138 / 117 | 1.60 |
| White of the eye, frame right | 159 / 130 / 116 | 1.37 |
| Grey tube, upper part | 131 / 109 / 99 | 1.32 |
| Grey tube, lower part | 97 / 84 / 80 | 1.21 |

- **The face:** Red over green over blue is normal for skin. There is no correct skin number to hit, so these values don't prove a fault.
- **The "neutrals":** They lean warm too, so part of what you see is shared by the whole scene and isn't only in his skin. That could be warm light, the grade or white balance; one frame can't say which.
- **How far to trust them:** Neither is a verified neutral. The eye white is a tiny patch that picks up pink from the lids. The tube is out of focus, its real color is unknown, and its warmth changes along its length.

**Decision: NO_CHANGE**

Forcing the tube or eye white to grey would also drain the golden background and rim light, and could push the already cool hair strands toward blue. Nothing here points to a face-only problem that would justify a mask.

**Check**

Play it against the shots before and after. If his skin jumps warmer only in this shot, that is a shot-matching problem, and a frame from the neighboring shot would let me compare them. If you simply want a cooler mood, that is a valid creative choice, but it isn't a repair.

**Limits**

These are pixel values from the PNG, not scope readings. I don't know the project color space, your viewer settings or the existing grade. If the face looks much more orange in your viewer than in this PNG, send the original "Save Current Frame" export or a viewer screenshot.

**Command / Output**

All commands were run from the skill's folder.

Cheek, frame left
```text
Command / Output
Command: python -m scripts.measure_roi "frame.png" --mode screenshot --roi 680,340,790,430
tool: scripts/measure_roi.py 0.4.2-beta.1, tool.git_blob_sha1 087d8729124a3f3a2dcd530873b1e1e9ef132e9e
file: frame.png, 1814055 bytes, sha256 4127b6339e1b20ae7306a115cced5d610187e950eb6ff6fe69a80bcf9e1053be, 8-bit, PNG sRGB chunk none
mode: screenshot; pixel provenance: screenshot_pixels_only; ROI 680,340,790,430, 9900 px
exact numbers: channel_mean_8bit R/G/B 148.129/97.428/82.609; channel_median_8bit R/G/B 152/99/84; near_code_black_fraction 0.0; near_code_white_fraction 0.0
limits: Screenshot pixels are not original video signal or NLE scope measurements; UI/display transforms, overlays and capture may change values.
warnings: none
```

Cheek, frame right
```text
Command / Output
Command: python -m scripts.measure_roi "frame.png" --mode screenshot --roi 1110,310,1200,400
tool: scripts/measure_roi.py 0.4.2-beta.1, tool.git_blob_sha1 087d8729124a3f3a2dcd530873b1e1e9ef132e9e
file: frame.png, 1814055 bytes, sha256 4127b6339e1b20ae7306a115cced5d610187e950eb6ff6fe69a80bcf9e1053be, 8-bit, PNG sRGB chunk none
mode: screenshot; pixel provenance: screenshot_pixels_only; ROI 1110,310,1200,400, 8100 px
exact numbers: channel_mean_8bit R/G/B 186.55/138.497/116.845; channel_median_8bit R/G/B 187/139/117; near_code_black_fraction 0.0; near_code_white_fraction 0.0
limits: Screenshot pixels are not original video signal or NLE scope measurements; UI/display transforms, overlays and capture may change values.
warnings: none
```

White of the eye, frame right
```text
Command / Output
Command: python -m scripts.measure_roi "frame.png" --mode screenshot --roi 1071,200,1087,210
tool: scripts/measure_roi.py 0.4.2-beta.1, tool.git_blob_sha1 087d8729124a3f3a2dcd530873b1e1e9ef132e9e
file: frame.png, 1814055 bytes, sha256 4127b6339e1b20ae7306a115cced5d610187e950eb6ff6fe69a80bcf9e1053be, 8-bit, PNG sRGB chunk none
mode: screenshot; pixel provenance: screenshot_pixels_only; ROI 1071,200,1087,210, 160 px
exact numbers: channel_mean_8bit R/G/B 158.519/129.562/115.844; channel_median_8bit R/G/B 160/130/117; near_code_black_fraction 0.0; near_code_white_fraction 0.0
limits: Screenshot pixels are not original video signal or NLE scope measurements; UI/display transforms, overlays and capture may change values.
warnings: none
```

Grey tube, upper part
```text
Command / Output
Command: python -m scripts.measure_roi "frame.png" --mode screenshot --roi 1680,60,1740,100
tool: scripts/measure_roi.py 0.4.2-beta.1, tool.git_blob_sha1 087d8729124a3f3a2dcd530873b1e1e9ef132e9e
file: frame.png, 1814055 bytes, sha256 4127b6339e1b20ae7306a115cced5d610187e950eb6ff6fe69a80bcf9e1053be, 8-bit, PNG sRGB chunk none
mode: screenshot; pixel provenance: screenshot_pixels_only; ROI 1680,60,1740,100, 2400 px
exact numbers: channel_mean_8bit R/G/B 130.534/109.435/98.698; channel_median_8bit R/G/B 132/111/100; near_code_black_fraction 0.0; near_code_white_fraction 0.0
limits: Screenshot pixels are not original video signal or NLE scope measurements; UI/display transforms, overlays and capture may change values.
warnings: none
```

Grey tube, lower part
```text
Command / Output
Command: python -m scripts.measure_roi "frame.png" --mode screenshot --roi 1800,600,1850,740
tool: scripts/measure_roi.py 0.4.2-beta.1, tool.git_blob_sha1 087d8729124a3f3a2dcd530873b1e1e9ef132e9e
file: frame.png, 1814055 bytes, sha256 4127b6339e1b20ae7306a115cced5d610187e950eb6ff6fe69a80bcf9e1053be, 8-bit, PNG sRGB chunk none
mode: screenshot; pixel provenance: screenshot_pixels_only; ROI 1800,600,1850,740, 7000 px
exact numbers: channel_mean_8bit R/G/B 96.791/83.984/79.852; channel_median_8bit R/G/B 101/88/84; near_code_black_fraction 0.0; near_code_white_fraction 0.0
limits: Screenshot pixels are not original video signal or NLE scope measurements; UI/display transforms, overlays and capture may change values.
warnings: none
```
