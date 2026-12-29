# Compatibility

The skill is one `SKILL.md` for every assistant. Its first step checks what the current app can do: see the image, run code, read the received file, read the skill's files. This table lists only what was actually run.

| Environment | Date | What was checked | Result |
|---|---|---|---|
| Codex CLI 0.180.0, model gpt-6-luna, high effort; skill cloned into a clean home folder or project, no user settings | 2026-12-29 | Three film frames and one repeat in Russian: skill found by itself, frame measured, verdict given | All four answers carry the command, the exact numbers and every tool warning |
| Claude Opus 5.6 as a Claude Code subagent; the skill was read from its folder by path | 2026-12-29 | Three film frames, including both README examples; two of them measured | Verdicts given; numbers in the examples match a separate run of the tool |
| Claude Code 2.1.358 | 2026-12-29 | Only that a clean project lists the skill | Listed. No full clean run of this release yet |
| Claude Code 2.1.328, model Sonnet 5.5, clean project | 2026-11-19 | Previous version, a real Final Cut Pro 11.1.1 frame | Skill loaded by itself, numbers match the reference |
| ChatGPT (web, Work mode), model shown as 6.2 Sol with Max effort; the skill uploaded as a personal skill | 2026-12-29 | Both README frames, one run each | Skill found by itself and measured. Verdicts `CHANGE` and `VERIFY`; the numbers match a separate run on the same received files, and every tool warning is there. PNG frames arrived as 8-bit WebP |
| Other apps | | Not checked for this release | |

## Good to know

- **No code execution:** the assistant should say so and give observations without numbers.
- **`numpy` or `Pillow` missing:** `capability_check.py` still runs and reports them as MISSING; `measure_roi.py` can't. Install with `python -m pip install -r requirements.txt`, using the same Python the assistant runs.
- **Codex sandbox:** the assistant may be unable to install packages by itself, so do it once beforehand.
- **Re-encoded images:** some chat apps convert attached images. A 16-bit Final Cut Pro PNG once arrived as 8-bit without its sRGB tag. The capability check shows bit depth and the tag, so you can tell. On 2026-12-29 ChatGPT turned both attached PNG frames into 8-bit WebP; medians in the eight measured areas moved by up to 3 codes out of 255. If you need exact values, try sending the frame inside a ZIP: that kept the file intact in an earlier version, but it was not re-checked for this release.
