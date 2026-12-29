# Shot matching without flattening intent
1. Select a meaningful reference, preferably same scene/light/speaker/object; verify input/output transform consistency. Match within story, not to a universal median or saturation.
2. Compare subject-to-background brightness relation, overall density, skin complexion within illuminant, saturation hierarchy, highlight texture, and palette. In a dialogue scene, two angles may legitimately have different shadows.
3. Compare equivalent moments and frame regions. A global all-pixel RGB average is biased by frame composition, costumes, backdrops and crop.
4. If scene's lighting intent changes, preserve the difference; note whether continuity should be emotional rather than pixel-identical.
5. Use NLE comparison viewer/frames when possible; propose one step, verify in motion. Tools may report region statistics only when both sources have known compatible encodings; otherwise abstain.
Source: Alexis Van Hurkman *Color Correction Handbook* (matching); Bruce Block *The Visual Story*.
