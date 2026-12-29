# Sources, provenance and third-party boundary
## Official vendor docs
- Apple FCP waveform modes: https://support.apple.com/guide/final-cut-pro/waveform-monitor-display-options-ver761c9d9d/mac
- Apple FCP 11.x release notes: https://support.apple.com/en-us/102825
- Adobe Lumetri scopes: https://helpx.adobe.com/premiere/desktop/correct-color/add-color-effects/display-lumetri-scopes.html
- Adobe color management: https://helpx.adobe.com/premiere/desktop/correct-color/set-up-color-management/about-color-management.html
- Blackmagic official Resolve 20 Colorist Guide: https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Colorist-Guide.pdf
## Books (not redistributed)
Alexis Van Hurkman, *Color Correction Handbook*; Charles Poynton, *Digital Video and HD*; David Stump, *Digital Cinematography*; Blain Brown, *Cinematography*; Herbert Zettl, *Sight, Sound, Motion*; Bruce Block, *The Visual Story*; Johannes Itten, *The Art of Color*; Josef Albers, *Interaction of Color*.
Sources are advisory; distinguish a book's example values from a signal standard or artistic universal.
## Code prior art
- https://github.com/isaacrowntree/color-grade-ai (MIT) was studied as prior art for ROI statistics, clip sampling, Log/display ambiguity and shot matching. No code was copied from it, and its target values are not used here.
- The scripts in `scripts/` were written independently as small read-only diagnostic helpers.
## Limitations
- Screenshot pixels are not original video codes or native application scopes.
- Numerical diagnostics cannot certify artistic quality.
- Local tests use synthetic frames and do not verify behavior of real FCP 11 application or subjective color quality.
