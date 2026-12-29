# Color Science & Cinematic Analysis

**English** · [Русский](README.ru.md)

A skill for Claude Code and Codex that looks at a frame from your edit the way a careful colorist would. It tells you what to leave alone, and when something does need work, it gives you one reversible step and a way to check it. It doesn't make LUTs and it doesn't grade for you.

![Left: the ungraded frame with three measured areas. Right: a rough preview of the suggested step.](docs/images/face-first.jpg)

**Our test question:** "His eyes get lost and the green background pulls attention. I want the viewer to look at his face first. What exactly would you change?"

**What the skill noticed.** The eye area (1) is far darker than the cheek right below it (2): median R/G/B 64/43/43 against 175/117/109. There are no near-black pixels in the eye sample, so there is something to lift. The leaves (3) do compete, but muting them would leave the eyes just as dark.

**What to change.** One soft oval mask on the face, midtones up by about 10% as a starting point, everything else untouched. Leave the green for later.

**When to undo it.** The brows and pupils turn grey, the skin looks pale, or you notice a lit oval.

Left is the ungraded camera frame. Right is our own rough preview of that step, made outside Final Cut Pro. [Full answer and how it was produced](docs/examples/face-first.md).

## Sometimes the answer is "don't touch it"

![A warm close-up with five measured areas](docs/images/orange-skin.jpg)

**Our test question:** "His skin looks very orange to me. Should I cool it down?"

**The skill answered: no.** The skin is warm (1, 2), but so are the white of the eye (3) and the grey tube (4, 5), and the golden light on his hair explains it. The blue strip at the right edge is still blue. Cooling the shot would drain the golden light and push the cool strands of hair toward blue. [Full answer](docs/examples/orange-skin.md).

## Install

**Claude Code**

```sh
git clone https://github.com/antonintelligencelab-dotcom/color-science-skill ~/.claude/skills/color-science-cinematic-analysis
```

**Codex**

```sh
git clone https://github.com/antonintelligencelab-dotcom/color-science-skill ~/.agents/skills/color-science-cinematic-analysis
```

To get measurements as well as observations, install two Python packages (Python 3.10+). Run this in the skill's folder with the same Python your assistant uses:

```sh
python3 -m pip install -r requirements.txt
```

Start a new session and give it a frame. Final Cut Pro's **Save Current Frame** export works well. Say which editor you use and what you want the shot to feel like.

## What to ask

| You ask | You get |
|---|---|
| "What works in this frame and what doesn't?" | Observations only, no corrections |
| "Does this shot need correction?" | One verdict: `NO_CHANGE`, `VERIFY` (one thing to check first) or `CHANGE` (one step, how to see it worked, when to undo it) |
| "Try a warmer mood" | A reversible A/B experiment that doesn't call your original wrong |
| "Measure the skin here" | Pixel statistics with the exact command, file hash and every warning the tool printed |

It knows the scopes and controls of Final Cut Pro 11, DaVinci Resolve 20 and Premiere, and it answers in your language.

## Honest limits

- It is a second pair of eyes. Two assistants can choose a different first step: on the frame above Claude lifted the face, and Codex muted the leaves first.
- One still says nothing about how a mask or a grade holds in motion.
- The numbers describe the pixels of the file you gave it. They are not IRE, nits or your scopes.
- Nobody has tested it blind against professional colorists. The automated tests check the tools and the rules in the text, not taste.
- Checked with Claude, Codex and ChatGPT only. ChatGPT compresses attached images, so its numbers can be slightly off. Details in [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).
- Your frame goes to the company behind your assistant, as with any image you attach. The scripts themselves send nothing anywhere.

## How it differs

[color-grade-ai](https://github.com/isaacrowntree/color-grade-ai) measures a frame, fits a correction and gives you a `.cube` LUT for Resolve or Premiere. If you want a ready-made LUT, take that one. This skill stops earlier: it asks whether a correction is needed at all and leaves the grading to you.

## Tell me what happened on your frame

The most useful thing you can send is what changed on your own shot, including "it was wrong". [Open an issue](../../issues/new/choose), there are four short questions. Don't attach client footage you can't publish.

Author: Anton Yurchenko, [AntonAvtoAI.ru](https://antonavtoai.ru).

## What's inside

| File | What it does |
|---|---|
| `SKILL.md` | The skill itself; `references/` are read when needed |
| `scripts/capability_check.py` | Shows that code really ran and inspects the file it received |
| `scripts/measure_roi.py` | Pixel statistics for a region, read-only |
| `scripts/region_views.py` | Saves PNG crops of a region to a folder you choose, only when asked |
| `scripts/scope_context.py` | Tells whether a scope reading can be interpreted with its mode and units |

Tests: `python -m pip install -r requirements-dev.txt && python -m pytest -q tests`. Changes: [CHANGELOG.md](CHANGELOG.md).

## License and credits

Code and text: MIT.

Film frames in `docs/images/`: *Tears of Steel*, (CC) Blender Foundation | [mango.blender.org](https://mango.blender.org), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Changes: cropped and resized, areas marked; the first frame was converted from linear EXR to sRGB, and its right half has the preview correction.
