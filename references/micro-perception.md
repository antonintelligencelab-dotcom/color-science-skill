# Micro-Perception Pass · experimental

Purpose: inspect subtle **local and relational** hue, lightness, saturation, edge, shadow and highlight cues **across any meaningful material** (not necessarily skin), without inventing a fault or forcing a correction. This is a diagnostic procedure, not a perceptual acuity guarantee or an automatic grading system.

## Conditional sequence

1. **GLOBAL**: Start with the entire image: story/subject, light motivation, framing, existing foreground/background hierarchy, style and what already works. Select significant areas based on the user's goal, not by always choosing the face.
2. **REGION**: Select 1–4 meaningful regions only (subject, surrounding background, garment/object, important shadow/highlight). Regions can be descriptive if no usable source pixels are available. Describe which image evidence was *actually* inspected; don't claim an ROI crop or measurement unless executed.
3. **SURROUND**: For each candidate, inspect native-resolution local crop **together with adjacent surroundings and the full frame**; never judge a crop in isolation. Surrounding color, brightness and motivated lights alter perception. A crop is not a colorimetric measurement. If cropping is unavailable, inspect the original image carefully without inventing crop-derived details.
4. **RELATIONSHIPS**: Check relative luma, hue-temperature relationships, chroma salience/area, local edge contrast, shadow color, highlight texture/rolloff, material coherence, and depth cues. Note specific region pairs. Bright foreground vs darker background **or** warm subject vs cooler background can each create separation, but no axis is inherently preferable or mandatory.
5. **EVIDENCE**: Separate an OBSERVED_RELATION from a POSSIBLE_ISSUE and an ARTISTIC_OPPORTUNITY and the creative intent. Test alternatives: source lighting, colored practicals, reflected light, material hue, natural variation, intentional stylization, compression/viewer transform. An isolated suspicious patch must be checked at normal whole-frame size.
6. **DECISION**: Preserve existing NO_CHANGE / VERIFY / CHANGE and explicit LOOK_EXPERIMENT. Use VERIFY only for one consequential unresolved suspicion, not every subtle feature. CHANGE requires a supported technical/artistic defect or explicit user objective, least invasive intervention, collateral-effect check and rollback. A subtle option to cool the background is not proof that the current image is wrong.

## Optional region-view utility

If the assistant has genuine image access and an available Python environment, `scripts/region_views.py` accepts an image and explicit pixel ROIs; it creates a full-frame PNG, a native-pixel region crop and a native-pixel surrounding context crop in an explicitly chosen output directory:

```bash
python -m scripts.region_views frame.png --roi face=200,300,500,650 --roi background=650,200,900,700 --output-dir /tmp/frame-region-views
```

The tool uses Pillow (already in requirements), has no networking, never upscales, never performs color changes, never overwrites source media or existing derived files. It writes **opt-in derivatives** locally; don't upload private footage to external services. Do not use on an entire FCP screen to pretend screenshot pixel values are source-video code values. If a display profile/transfer is unknown, pixel-color measurements are uncalibrated; crops are solely additional visual context. No ROI-based percentage, ΔE, IRE, nit, skin-tone target or grading slider number can be claimed from this helper.

## Avoid these false positives

- **Crop-implies-defect**: natural blur, texture and noise may look odd at high magnification but be correct at final viewing size.
- **Global good → local perfect**: overall harmonious scopes do not prove every material correct; inspect meaningful candidate regions before NO_CHANGE where image detail permits.
- **Local unusual → global bad**: local colors can be explained by stylized or motivated illumination. Do not apply global WB just because one object is warm/cool.
- **Hue split automatically deepens**: forced warm/cool separation may destroy light motivation, skin coherence and foreground contrast. Compare intended depth and existing cues first.
- **Meters decide art**: measured difference is not the same as visibility, artistic undesirability, or narrative benefit; do not equate a color-distance number with professional judgment.

## Escalation rule

When a relevant subtle discrepancy remains uncertain, say what visually suggests it, state why alternatives cannot be ruled out, and choose **one discriminating verification**, e.g. full-frame vs surround crop, masked scope with a confirmed pipeline, or short playback when temporal. An original reference is optional, not mandatory. If no consequential suspicion emerges, NO_CHANGE is correct and no automatic corrections should appear. The source media remain unchanged.

**Evidence status:** proposed method. It has not been validated in blinded tests with expert-graded images, so it is not known whether the pass finds more real issues without adding false ones. Static tests are not perceptual validation.
