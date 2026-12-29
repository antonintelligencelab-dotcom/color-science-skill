# Adobe Premiere / Lumetri Scopes (2026)
Lumetri Scopes supports Waveform, Parade, Vectorscope and Histogram. Adobe documents 8-bit, 10-bit, float and HDR display modes; in HDR, the readout can use 0–10000 nits. Scope mode and color-management output space must be identified before making claims.
**Clamp Signal** constrains only the Lumetri Scopes display of >100 or <0 IRE; it does NOT change clip or exported pixels. Never call clamped display evidence of exported clipping.
Color management may convert camera log/raw to working/output space with tone mapping. Verify the sequence Color Setup, Input/Output transforms and whether Preserve RGB is active. The Program Monitor and scopes reflect the relevant output conversion; do not interpret those pixels as untouched Log.
Use Basic Correction/Curves/Color Wheels & Match/HSL Secondary if actually present in the observed version. Do not invent equivalence between Lumetri sliders and Final Cut Color Wheels.
Official: https://helpx.adobe.com/premiere/desktop/correct-color/add-color-effects/display-lumetri-scopes.html
Color management: https://helpx.adobe.com/premiere/desktop/correct-color/set-up-color-management/about-color-management.html
