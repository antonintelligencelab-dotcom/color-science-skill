# DaVinci Resolve 20
Resolve scopes can show Waveform, RGB Parade, vectorscope and histogram with selectable channels and scales. The official Colorist Guide demonstrates a waveform on 10-bit 0–1023 code-value scale; do NOT treat that example as an immutable scope mode, IRE unit conversion or gamma.
Before interpretation record the active scope mode/settings, project color-science mode (DaVinci YRGB / color managed / ACES), timeline/output space, node placement, and whether CST/RAW input transforms are already active.
Scopes can show image-region luminance architecture; channel divergence on saturated objects is not proof of WB error. A flat black sky need not occupy midtones. Matching prioritizes subject relationships and narrative light rather than numerical histogram convergence.
If using nodes, know whether a requested change is a primary operation, qualifier, window, tracker or output transform. Do not map Resolve node/Gamma/Gain value to an FCP Color Board number.
Official 2025 Blackmagic training: https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Colorist-Guide.pdf
