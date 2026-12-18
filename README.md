# oneforall

[简体中文](README.zh-CN.md)

**99 film styles · 15 categories · 7 motion looks · 1 agent skill**

Direct an animated short, build a UI reel from screenshots, or find out why a camera move feels stiff. Choose the visual style, plan what stays on screen between shots, and render a film from one HTML timeline.

[Browse the styles](styles/README.md) · [Motion examples](cases/README.md) · [Rendering guide](references/integration.md) · [License and credits](LICENSE)

<p align="center">
  <img src="docs/orbit.gif" width="720" alt="A coral satellite accelerates around a mint ring, settles, and holds above the oneforall title">
</p>

The [orbit study](templates/starter.html) uses a spring to move the satellite. Its position also drives motion sampling and the framing check. When it stops, the renderer checks that the image stays still.

## Pick a visual direction

| [Impasto](styles/impasto/STYLE.md) | [Blueprint](styles/blueprint/STYLE.md) | [Ukiyo-e](styles/ukiyoe/STYLE.md) |
|:---:|:---:|:---:|
| [![Rain in a painted square](styles/impasto/poster.jpg)](styles/impasto/DEMO.md) | [![Engineering drawing](styles/blueprint/poster.jpg)](styles/blueprint/DEMO.md) | [![Wave and mountain](styles/ukiyoe/poster.jpg)](styles/ukiyoe/DEMO.md) |
| [**Brick Toy**](styles/brick-toy/STYLE.md) | [**Pixel RPG**](styles/pixel-rpg/STYLE.md) | [**Risograph**](styles/risograph/STYLE.md) |
| [![Toy rocket](styles/brick-toy/poster.jpg)](styles/brick-toy/DEMO.md) | [![Pixel adventurer](styles/pixel-rpg/poster.jpg)](styles/pixel-rpg/DEMO.md) | [![Three-color bicycle print](styles/risograph/poster.jpg)](styles/risograph/DEMO.md) |

Open [gallery/styles.html](gallery/styles.html) locally to search by subject, category, English name, Chinese name or folder. The [motion gallery](gallery/gallery.html) demonstrates movement separately from style. Each style includes a direction guide, a poster, example code and production notes. You can also [save a personal style](MY-STYLES.md).

## Install in Claude

Open the [latest release](https://github.com/singhchandannn/oneforall/releases/latest) and use **one** of the attached ZIPs. If there are no release assets yet, follow the [build and upload guide](docs/CLAUDE_INSTALL.md).

| Where you are installing | File to upload | What you get |
|---|---|---|
| Claude Desktop or web, Customize → Plugins | `oneforall-plugin.zip` | All 99 styles, film examples, posters, motion clips, galleries and production tools |
| Customize → Skills → Upload a skill | `oneforall-skill.zip` | All 99 style guides and demo notes, seven looks and core tools without the large sample assets |

Upload the chosen ZIP intact. The automatic GitHub **Source code** archives include an extra folder. Use the named release assets for Claude uploads.

For Claude Code, install this repository as a marketplace from the terminal.

```sh
claude plugin marketplace add singhchandannn/oneforall
claude plugin install oneforall@singhchandannn-oneforall
claude plugin list
```

Start a new session and try `/oneforall:oneforall List the styles in Painting & Illustration.` In chat, choose **oneforall** from the skills menu. Install only one edition to avoid duplicate suggestions.

## Install the skill from a local folder

Copy the entire `oneforall` folder into your agent's skills directory. The agent should see `oneforall/SKILL.md` directly. When extracting a ZIP, keep only one enclosing folder named `oneforall`.

| Agent | User installation path |
|---|---|
| Codex | `~/.agents/skills/oneforall/` |
| Claude Code | `~/.claude/skills/oneforall/` |

For a Git installation, choose **one** destination.

```sh
# Codex
git clone https://github.com/singhchandannn/oneforall.git ~/.agents/skills/oneforall

# Claude Code
git clone https://github.com/singhchandannn/oneforall.git ~/.claude/skills/oneforall
```

Restart or refresh the agent. Try one of these prompts.

> Use oneforall to make a 20-second vertical film about the first Mumbai monsoon shower. Paint it in watercolor. Follow one raindrop through the shots and hold the final line for two seconds.

> Use oneforall to turn my screenshots into a 15-second product demo. Keep the selected item visible between views. Stop the camera wherever the viewer needs to read.

> Use oneforall to review this animation. Show where the rhythm goes flat, check for clipping and keep the existing hard cuts.

## Set up rendering

The guides and galleries work from a local copy. Rendering needs Node.js 20+, Python 3.11+ and FFmpeg 7+ with ffprobe on PATH. Use Python 3.11–3.13 for the optional voice tools. Run commands from this folder.

```sh
python scripts/check.py
```

This reports local tools and missing packages without downloading anything. Use `python3` where needed. If the dependencies are already installed, continue to the first render. The following installation commands may download packages and browser files.

**macOS, Linux or Git Bash**

```sh
sh scripts/setup.sh deps motion
```

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-motion.txt
.\.venv\Scripts\python.exe -m playwright install chromium --only-shell
npm.cmd ci
node node_modules/playwright-core/cli.js install chromium-headless-shell
.\.venv\Scripts\python.exe scripts/check.py --strict
```

The combined command prefers the local `.venv`. Set `ONEFORALL_PYTHON` to select another interpreter and `PLAYWRIGHT_CHROME` to use an existing compatible browser executable. The native Node renderer needs `playwright-core`. Three.js scenes also need `three`. Both are in the lockfile.

## Make a first render

```sh
node scripts/oneforall.mjs init ../orbit
node scripts/oneforall.mjs render ../orbit --out ../orbit/draft.mp4 --workers 2
node scripts/oneforall.mjs verify ../orbit ../orbit/draft.mp4
```

Open `../orbit/draft.mp4`. The 3.6-second starter is silent. Edit its `index.html` to build your scene. The starter writes to a new or empty folder. Existing compositions can go straight to `render`.

| Goal | Command or option |
|---|---|
| Vertical project | `node scripts/oneforall.mjs init ../short --portrait` |
| Collect sound cues | `node scripts/oneforall.mjs events ../orbit --out ../orbit/events.json` |
| Check three frames | `node scripts/oneforall.mjs stills ../orbit --times 0,0.85,2.7 --out ../orbit/sheet.png` |
| Review movement and framing | `node scripts/oneforall.mjs probe ../orbit --fps 30` |
| Add a finished sound mix | Append `--sfx ../orbit/mix.wav` to the render command |
| Change motion blur | Use `--shutter 180` for moving shots or `--shutter 0` for sharp frames |
| Protect an edit | Set `window.__meta.cuts` or `window.CUTS` to an array of cut times in seconds |
| Export at 60 fps | Use `--fps 60` to keep dimensions, or `--final` for twice the width and height at 60 fps |

## What is included

| Area | Tools and guides |
|---|---|
| Direction | [Story, camera and delivery](DIRECTOR.md), [motion planning](MOTION.md), [custom styles](MY-STYLES.md) |
| Animation | [Motion functions](references/motion-library.md), [UI reels](references/ui-reel.md), [3D](references/3d.md), [footage](templates/footage.example.json) |
| Sound and language | [Sound design](references/sound.md), [voice and subtitle timing](scripts/vo_tools.py), [music and instruments](core/audio/INSTRUMENTS.md) |
| Review | [Reference analysis](references/reference-deconstruction.md), [rhythm](references/rhythm.md), [readability](scripts/legible.py), [pixel comparison](scripts/frame_diff.py) |
| Production | [Shared timeline](references/integration.md), [technical guide](TECHNIQUE.md), [native tools](core/README.md) |

**Optional resources.** Voice, Japanese pronunciation and modeled strings use `requirements-voice.txt`, `requirements-japanese.txt` and `requirements-music.txt` respectively. Model weights, instrument sample packs, HDRIs, some demo fonts and original source footage are separate. Three styles marked ✦ require image generation. Some voice services need a connection. Check the chosen style before working offline.

For a local model, follow [the voice file guide](core/tts/KOKORO-SOURCES.md). For verified asset archives, use the filenames in [tools/assets.json](tools/assets.json), put them in `.release/` and run `sh tools/fetch.sh voice`, `sh tools/fetch.sh hdri` or `sh tools/fetch.sh instruments <library>`. Remote pack downloads require an available release and explicit `ONEFORALL_FETCH=1`. The skill does not assume those releases exist.

## Tests

```sh
npm test
python scripts/smoke.py
```

Run the smoke test with the Python environment used for rendering. It checks a vertical render, a still hold, event export, audio muxing and both sides of a hard cut. See [maintenance](MAINTAINING.md) for catalog updates.

## License and credits

Maintained by **singhchandannn**. This distribution combines materials with different licenses, including noncommercial terms. Review [LICENSE](LICENSE), [REUSE.toml](REUSE.toml) and the asset credits before redistribution or commercial use.
