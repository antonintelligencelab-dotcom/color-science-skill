# Final Cut Pro 11.x scope profile (reviewed from Apple documentation)
**Version gate:** verify exact FCP version and UI screenshot. Apple's live manual may include later releases; do not assume a 12-only menu or renamed control exists in 11.1.1.
- Apple Waveform options include RGB Parade, RGB Overlay, individual R/G/B, Luma, Luminance, Chroma, Y′CbCr Parade. **Luma** applies to Rec.709, Rec.2020, HLG; **Luminance** is for Rec.2020 PQ. Nits scale is PQ-specific. IRE and millivolts are alternative scale units where supported.
- RGB Parade R/G/B channel offsets are *not* automatically incorrect WB. Inspect supposedly neutral region and motivated colored sources; wide-gamut negative components may indicate out-of-gamut components.
- Vectorscope orientation/Mark3 graticule and skin-tone indicator matter: identify actual mode before interpreting angle.
- FCP11 correction choices: Color Board (zonal exposure), Color Wheels (hue/saturation/brightness tonal regions), Color Curves (tonal and channel shaping), Hue/Saturation Curves (selective material cleanup), Color Adjustments (integrated controls); masks are optional, not default.
- Check camera LUT / Color Conform / project color space / HDR Tools before any creative LUT to avoid double transforms. Do not assume iPhone footage is SDR solely from extension.
- In a still-only case, favor checking the viewer image + signal scales over numbers guessed from graph thickness. Do not transfer the screenshot's display RGB into source Rec.709 scope readings.
Official Apple waveform: https://support.apple.com/guide/final-cut-pro/waveform-monitor-display-options-ver761c9d9d/mac
Apple release notes FCP11.1/11.1.1: https://support.apple.com/en-us/102825

## Inspector evidence matrix
| Visible surface | Can support | Cannot establish by itself |
| --- | --- | --- |
| Viewer | apparent look, hierarchy, subject visibility | what Color Wheels or LUT were set, sensor/raw clipping |
| Scopes (identified mode) | trace position and relative distribution of currently displayed signal | which hidden effect produced the trace, exact camera WB |
| **Video Inspector** | visible Transform/Crop/Stabilization/Color Conform controls | content, values or existence of **Color Inspector** corrections |
| **Color Inspector / Effects** | effects/grade parameters that are actually exposed and legible | hidden prior edits, another selected clip's settings or artistic intent |
| Explicit clip history | stated prior decisions, if clip identity matches | proof a former effect remains enabled without confirmation |

Do not say a correction stack is properly assembled when only Video Inspector is visible. The visible Color Conform setting does not fully specify all source-to-display transformations, LUTs or earlier adjustments. If unknown settings do not affect a viewer/scopes diagnosis, do not force an Inspector screenshot.
