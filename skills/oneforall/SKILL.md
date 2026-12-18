---
name: oneforall
description: "Direct and render original animated films, explainers, product launches, UI reels and 3D sequences. Use for choosing or adapting one of 99 film styles, planning storyboards, matching motion references, timing captions and sound, or fixing abrupt camera moves, clipping and pacing."
license: "Mixed terms including noncommercial restrictions. See LICENSE."
metadata:
  version: "1.1.0"
---

# Oneforall for Claude

Use the request as the brief. Answer in the user's language and keep all output in a separate, writable project directory. Quote paths containing spaces. No package installation or network access is needed to browse the styles.

## Find the installed library

1. Use `${CLAUDE_PLUGIN_ROOT}` as `LIB` when it has `styleboard/catalog.json`, `AGENTS.md` and `scripts/oneforall.mjs`. If the placeholder is unavailable, check the plugin root two directories above this file. Only use a directory containing those resources.
2. In a sandbox exposing only this skill, use the folder beside this file when it contains those resources. The compact edition includes the style guides, demo notes, seven looks and core production tools. Use the text catalog in place of posters. Full example projects, galleries and some 3D assets require the full plugin or a user-provided checkout. Do not assume unavailable resources have loaded.
3. Read `WORKFLOW.md` at `LIB` for the full procedure. In the Git checkout it is named `SKILL.md` at the repository root. Resolve its links relative to `LIB`. If neither location is accessible, explain what is missing and use a user-provided library folder. Never download the repository automatically.

## Use the library

- For style selection, consult `styles/README.md` or `styleboard/catalog.json`. Use the actual English names, slugs and categories. For a specific look, read `styles/<slug>/STYLE.md`. For a browsing request, stop after answering the question.
- For a new film, follow `AGENTS.md`, `DIRECTOR.md` and the workflow. Write an original treatment before studying example scenes. Respect explicit timing, aspect ratio, audio, cut and offline instructions. For motion work, use `MOTION.md` and `references/integration.md`.
- Run `python scripts/check.py` from `LIB` before rendering. If the installed library is read-only, use a writable project copy for dependency setup. Keep generated files outside the installation and verify the actual output before reporting a successful render.
