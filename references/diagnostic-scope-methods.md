# Scope diagnosis — protocol
1. Name **application/version, scope type, mode, scale, color-space pipeline** from evidence; if not visible, do not guess. Each screen is a trace of an application-defined stage of processing, not interchangeable raw pixel measurements.
2. Map picture locations to waveform x-position where horizontal-position mapping applies. Large flat low trace can be intentional darkness; inspect where relevant detail should exist. Determine whether artifacts might be due to grade, source, scope mode, monitor, or screen capture.
3. RGB Parade/Overlay: compare channels **at candidate neutral regions**, not whole-image maxima. Strong R from a red shirt or sunset can be correct. Negative RGB components in a wide-gamut workflow may be out-of-gamut components, not automatically clipping.
4. Vectorscope: angle is hue direction, radial distance generally chroma magnitude, but graticule, orientation and scale vary. Skin reference/target marks are guides. Do not identify a masked skin-only trace without an actual isolation.
5. Histogram aggregates spatial information; it cannot show where highlights occur. Waveform is spatially informative, but even a peak at a limit does not show that sensor detail is unrecoverable.
6. Need a *targeted* next observation? Ask for one screenshot with readable axes and project color-space setting, or one reference frame/ROI; avoid lengthy intake forms.
7. Choose technical correction only after separating technical errors from intentional density, motivated light, project palette and story intent.
Never quote numeric IRE/nits values without a legible axis and evidence of which pixels produce the trace. Never derive an FCP scope from a screenshot ROI with a Python script.

## evidence-to-action mapping
Never turn a scope shape directly into an instruction. Identify *which visible image region* plausibly produces the trace (use spatial mapping/isolated ROI if available), what physical or stylistic explanation fits, and whether a defect matters to hierarchy/delivery. An aggregate RGB or vectorscope trace cannot certify skin color without actually isolating skin.
Evidence chain: program/version → trace mode/scale/pipeline → affected region/observed defect or explicit art request → control with least spill → A/B and rollback. If a link is missing, choose VERIFY for consequential uncertainty or NO_CHANGE when no defect/goal is present.
Do not claim that healthy low-code detail is unrecoverable just because parts of the waveform touch its floor. Do not diagnose exact skin IRE from an aggregated viewer screenshot or claim a precise waveform location without readable axes.
