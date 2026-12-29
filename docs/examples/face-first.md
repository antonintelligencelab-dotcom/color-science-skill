# Example: "look at his face first"

![The frame with measured areas and a rough preview](../images/face-first.jpg)

**Frame.** Ungraded camera footage, linear EXR converted to a 16-bit sRGB PNG without any correction. Film frame: *Tears of Steel*, (CC) Blender Foundation | mango.blender.org, CC BY 3.0.

**Request.** "This is a frame from my edit in Final Cut Pro. His eyes get lost and the green background pulls attention. I want the viewer to look at his face first. What exactly would you change? Measure what you need."

**Runs.** Three with this request. The first Claude run gave two corrections at once, which breaks the skill's own rule, so the rule was made explicit. The answer below is the next Claude run (Opus 5.6). Codex (gpt-6-luna) also chose `CHANGE` with one step, but a different one: mute the leaves by 10–15% first, then look at the eyes again.

**What was edited.** Only file paths were shortened. The marks and the preview in the image were added afterwards; the preview is milder than a literal 10% lift.

---

**Image:** I can see the frame. **File:** `frame.png`, 11206632 bytes, sha256 fcc0745d4cd7ef8bc95963f406c317b28c82a28b54beb7609c0e03926015fa49, 16-bit PNG with an sRGB chunk, which fits a Final Cut Pro "Save Current Frame" export.
**Code:** `capability_check 0.5.0-beta.1 ran: blob e62aaad2ce81; Python 3.12.15, numpy 2.6.0, Pillow 13.0.0`. The skill's references and scripts are readable.

## Decision: CHANGE. Lift the midtones on his face with one soft mask.

Do this first and leave the green alone for now. In a rough test on a copy of your still, lifting the face opened the eye sockets and made the face read sooner. Muting the green calmed the trees, but the eyes stayed just as dark.

**In Final Cut Pro**
1. Select the clip and add a new **Color Board** correction, separate from any grade already there.
2. Add a **Shape Mask** to that correction. Make it an oval from mid-forehead to just below the chin, and keep the hair and jacket mostly outside.
3. Feather it widely, so the falloff ends in the hair and neck and not on the trees beside his cheek.
4. In **Exposure**, raise only **Midtones**. Start at about **+10%** and try +5% to +15%. This is a starting point to judge by eye, not a value calculated from the frame.
5. Leave Shadows, Highlights and Saturation where they are.

## Keep
- **Side light:** the soft shadow on his cheek and jaw gives the face shape and suits his mood. Open it slightly, but don't flatten it.
- **Separation:** he is sharp, the background is soft, and his dark hair already stands out against the trees.

## Diagnosis
Median pixel values, 0–255:

| Area | R | G | B |
|---|---|---|---|
| Eye on the left of frame, with lids and lashes | 64 | 43 | 43 |
| Lit cheek just below it | 175 | 117 | 109 |
| Leaves just right of his face | 116 | 126 | 71 |

- **Eyes:** the eye area is far darker than the cheek right below it. The brow shadow is natural for this light, so it isn't a technical fault, but it works against your goal. The iris and eye white are still visible, and the sampled area has no near-black pixels, so there is something to lift.
- **Green:** you're right that it competes. The leaves are clearly saturated, and their green value is slightly above the cheek's. They are also spread across much of the frame.

## Check
- **It worked if:** at normal viewing size, toggling the correction takes you to his eyes sooner and you don't notice a lit oval. On the waveform, the face part of the trace should rise while the background stays put.
- **Side effects:** the brows and pupils can turn grey, the skin can look paler, and the leaves by his cheek can glow.
- **Back off if:** you see any of those. Lower Midtones first, then tighten the mask.
- **In motion:** play the whole shot. If he moves, track or keyframe the mask. If the edge still shows, remove the correction.

If the trees still win after that, the next step would be a small saturation cut on the yellow-green leaves only. Send me a new frame with the face lift on and I'll check whether you need it.

## Limits
- One still can't show whether the mask holds through movement.
- I can't see your existing corrections or project color space. The numbers are pixel values from the PNG, not IRE or scope readings.
- Each number describes only its sampled patch, not the whole face or all the trees.

## Command / Output

All three were run from the skill folder.

**Eye**
```text
Command / Output
Command: python -m scripts.measure_roi "frame.png" --mode screenshot --roi 685,396,755,425
tool: scripts/measure_roi.py 0.4.2-beta.1, tool.git_blob_sha1 087d8729124a3f3a2dcd530873b1e1e9ef132e9e
file: frame.png, 11206632 bytes, sha256 fcc0745d4cd7ef8bc95963f406c317b28c82a28b54beb7609c0e03926015fa49, 16-bit, PNG sRGB chunk perceptual
mode: screenshot; pixel provenance: screenshot_pixels_only; ROI 685,396,755,425, 2030 px
exact numbers: channel_mean_8bit R/G/B 66.833/44.286/44.01; channel_median_8bit R/G/B 64/43/43; near_code_black_fraction 0.0; near_code_white_fraction 0.0
limits: Screenshot pixels are not original video signal or NLE scope measurements; UI/display transforms, overlays and capture may change values.
warnings: 16-bit source reduced to 8-bit codes by keeping the high byte (v >> 8); values may differ by at most 1 code from round(v / 257). | PNG declares sRGB (sRGB chunk); this is a file tag, not proof of the project or video transfer. Values are not converted.
```

**Lit cheek**
```text
Command / Output
Command: python -m scripts.measure_roi "frame.png" --mode screenshot --roi 695,435,740,470
tool: scripts/measure_roi.py 0.4.2-beta.1, tool.git_blob_sha1 087d8729124a3f3a2dcd530873b1e1e9ef132e9e
file: frame.png, 11206632 bytes, sha256 fcc0745d4cd7ef8bc95963f406c317b28c82a28b54beb7609c0e03926015fa49, 16-bit, PNG sRGB chunk perceptual
mode: screenshot; pixel provenance: screenshot_pixels_only; ROI 695,435,740,470, 1575 px
exact numbers: channel_mean_8bit R/G/B 175.772/119.256/111.429; channel_median_8bit R/G/B 175/117/109; near_code_black_fraction 0.0; near_code_white_fraction 0.0
limits: Screenshot pixels are not original video signal or NLE scope measurements; UI/display transforms, overlays and capture may change values.
warnings: 16-bit source reduced to 8-bit codes by keeping the high byte (v >> 8); values may differ by at most 1 code from round(v / 257). | PNG declares sRGB (sRGB chunk); this is a file tag, not proof of the project or video transfer. Values are not converted.
```

**Leaves right of his face**
```text
Command / Output
Command: python -m scripts.measure_roi "frame.png" --mode screenshot --roi 1080,370,1190,440
tool: scripts/measure_roi.py 0.4.2-beta.1, tool.git_blob_sha1 087d8729124a3f3a2dcd530873b1e1e9ef132e9e
file: frame.png, 11206632 bytes, sha256 fcc0745d4cd7ef8bc95963f406c317b28c82a28b54beb7609c0e03926015fa49, 16-bit, PNG sRGB chunk perceptual
mode: screenshot; pixel provenance: screenshot_pixels_only; ROI 1080,370,1190,440, 7700 px
exact numbers: channel_mean_8bit R/G/B 116.881/126.305/72.101; channel_median_8bit R/G/B 116/126/71; near_code_black_fraction 0.0; near_code_white_fraction 0.0
limits: Screenshot pixels are not original video signal or NLE scope measurements; UI/display transforms, overlays and capture may change values.
warnings: 16-bit source reduced to 8-bit codes by keeping the high byte (v >> 8); values may differ by at most 1 code from round(v / 257). | PNG declares sRGB (sRGB chunk); this is a file tag, not proof of the project or video transfer. Values are not converted.
```
