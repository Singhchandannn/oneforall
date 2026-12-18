---
name: oneforall
description: "Create code-rendered short films, explainers, animated stories, product launches, teasers, UI reels, 3D sequences and narrated demos. Use for style selection, custom styles, reference analysis, motion design, smoother animation, fixing slideshow-like cuts, camera choreography, footage capture, voiceover, sound, multilingual subtitles and render checks. Supports real material such as screenshots, recordings, maps, scans, data and archive footage. Also use for requests in Chinese including 短片、动效、动画、产品演示、风格库、配音 and 字幕."
license: "Mixed terms including noncommercial restrictions. See LICENSE."
metadata:
  maintainer: singhchandannn
  version: "1.0.0"
---

# oneforall

Use the directory containing this file as `LIB`. This is a single, self-contained skill tree. Use the installed copy. Do not clone, reset, update or publish a repository during film production. Keep each user's project separate from this skill. Use absolute paths when working across directories.

## Start with the request

Respond in the user's language. Respect explicit choices of material, format, style, duration, camera, cuts, frame rate, captions, approvals and network access. Do not repeat questions the brief already answers. For an empty invocation or style discovery, follow [AGENTS.md](AGENTS.md), including its language choice and personal style index. If an interactive question tool is unavailable, ask in chat.

| Task | Read next |
|---|---|
| Choose a look, make a film in a style, or direct a film from real material | [AGENTS.md](AGENTS.md), [style index](styles/README.md), chosen `STYLE.md` and [DIRECTOR.md](DIRECTOR.md) |
| Change, save or invent a style | [MY-STYLES.md](MY-STYLES.md) and the relevant style guide |
| Product launch, teaser, UI reel, narrated demo or 3D motion | [MOTION.md](MOTION.md), then the relevant guide under `references/` |
| Diagnose a stiff animation, abrupt transition, jitter, clipping or poor rhythm | [integration](references/integration.md), [rhythm](references/rhythm.md) and [reference analysis](references/reference-deconstruction.md) |
| Produce or export any film | [integration](references/integration.md), [TECHNIQUE.md](TECHNIQUE.md) and [tool reference](core/README.md) |

Use the same motion and sound workflow for styled films and product films. Product-only briefs can start from [the seven looks](looks/looks.json) or a supplied product, without a style picker. A user-specified style determines the visual rules. Use motion techniques within those rules. For diagnostics on an existing cut, measure the problem and make the smallest useful revision. Routine file conversion falls outside this workflow.

## Direct one film

1. **Check the brief and tools.** For production, run `python scripts/check.py` from `LIB` using the project interpreter. Summarize missing dependencies relevant to this film. Installation instructions live in [README.md](README.md). In offline mode, use local inputs and installed tools only. Set `ONEFORALL_FETCH=0` and avoid remote TTS, model downloads, remote footage, asset fetches and unreviewed demo build scripts. State any unavailable feature and offer a local path. Never invent missing media or evidence.
2. **Choose a concept.** Analyze a supplied reference before story decisions. Write one `TREATMENT.md` in the project with three distinct visual structures and one reasoned choice. Record the actual audience, delivery size, story, source rights and key constraints. Follow the treatment-before-demo rule in AGENTS. The documentary exception is limited to source collection. Use examples for technique.
3. **Plan the beats.** Include time ranges, content, the object or action that continues, camera position, reading holds, cuts and sound cues. A hard cut can preserve direction or meaning. Keep deliberate stepped animation, pixel art and intentionally still moments intact. Never add a dissolve, warp or zoom the user ruled out.
4. **Test the look.** Render frames from the actual composition, including fast motion and a reading hold. Review the framing at the delivery aspect ratio. Pause for approval when the user requests it.
5. **Produce.** Time voice and captions against real audio. Build a single deterministic page using [the shared timeline](references/integration.md). Add spring, tracking, action overlap or physical settling where they support the subject. Use timestamped audio events and one final mix. Choose either the combined shutter renderer or the native renderer according to the style.
6. **Verify and deliver.** Inspect movement, text, sound, event timing, first and last frames and both sides of every cut. Read the checks, fix failures and rerun them. Report any missing check. Deliver the requested film, subtitles, poster and reproducible project files as applicable. Never place a tool watermark or an automatic credit slate on a user's film. Retain required asset credits in the project.

For conflicting defaults, follow the explicit brief first, the chosen style next, then the integrated guidance here. The numbered protocol in MOTION applies to motion-led work. Its example timings, loudness, goals and output sizes are starting points for that format. Use the source frame rate for existing material unless a change is requested.
