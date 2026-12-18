# One project and one timeline

Run from the directory containing `SKILL.md`. The Node command starts a temporary server bound to IPv4 loopback and stops it when the Python job exits. It loads ordinary ES modules, relative project assets, `/core/`, `/lib/` and installed `/node_modules/` resources. It never installs packages. Serve trusted project files only.

## Start

```sh
node scripts/oneforall.mjs init ../demo --style blueprint
node scripts/oneforall.mjs stills ../demo --times 0,0.8,2.7 --out ../demo/stills.png
node scripts/oneforall.mjs events ../demo --out ../demo/events.json
node scripts/oneforall.mjs render ../demo --workers 2 --out ../demo/draft.mp4
node scripts/oneforall.mjs probe ../demo --fps 30
node scripts/oneforall.mjs verify ../demo ../demo/draft.mp4
```

The starter is a timing exercise. `--style` checks the folder name and records the guide in `TREATMENT.md`. Direct the actual picture from that guide. Replace the example, its title and events. Existing projects can skip `init`. Supply a directory with `index.html` or the path to a specific HTML file. Use `--portrait` at initialization for 1080×1920. Pass `--width 1080 --height 1920` on still, event, probe and verify commands for portrait. The renderer reads `__meta.w` and `__meta.h` or accepts those flags.

## Combine the interfaces

| Film page | Motion page | Meaning |
|---|---|---|
| `READY = true` | `__ready` promise | Assets and fonts loaded |
| `DUR` | `__meta.dur` | Duration in seconds |
| `render(t)` | `__seek(t)` | Draw the requested instant, awaiting assets |
| `EV` | `__events()` | Array of sound cues in seconds |
| `CUTS` | `__meta.cuts` | Intentional cut times in seconds |

Use either column as the main interface. Assign globals on `window`. The bridge supplies the missing methods only at runtime. A script-local constant such as `const DUR` must be exported as `window.DUR`. If both declare a duration they must agree. Render functions may return promises. The classic Node tools load the bridge for a motion page named `index.html`. The combined command handles both kinds without modifying source. For a simple standalone page with all files beside it, the individual Python tools still support local HTML paths directly.

For a style scene, add `<script src="/lib/motion.js"></script>` and optionally `<script src="/lib/ui_kit.js"></script>` before the page's module. Use `window.OM` and `window.UIK` alongside imports from `/core/lib.js`. See [motion functions](motion-library.md), [composition](composition.md), [UI reels](ui-reel.md), [product demos](product-demo.md) and [3D](3d.md). [The starter](../templates/starter.html) demonstrates a spring camera target, analytic travel, tracking boxes and a hold. The [footage template](../templates/comp.html) requires a project copy of `lib/motion.js` beside it and the frame sequences it references.

## Smooth motion without blurring the edit

- Evaluate from absolute time. Seed procedural detail. Cache precomputed trajectories. Seek out of order to detect hidden state. Avoid clock-driven animations while capturing.
- Let a shape, position, velocity, sound or visible cause connect neighboring actions. Vary beat lengths and plan periods of rest. Lock the camera during dense reading. Preserve deliberate cadence, including stepped frames.
- Define `window.__motion(t0,t1)` as a finite, nonnegative upper estimate of the largest screen displacement in CSS pixels over the interval, including camera movement and overshoot. Omit it for fixed sampling. Never use a constant zero to save time.
- Use `__meta.cuts = [1.25, 2.7]` for intentional cuts. Both shutter endpoints are clamped to the same shot. The first new frame belongs to the new shot. For sharp pixel art, intentional stops or a blur-free brief, use `--shutter 0`. The native renderer also captures crisp individual frames.
- Set `__meta.read = [[2.6,3.5]]` for still reading windows. Report moving camera state in `__cam(t)`. For a moving cursor over otherwise fixed text see the live-box format in [render.py](../scripts/render.py). Add `__track(t)` boxes and `__meta.inFrame` for canvas or 3D subjects. A score with zero measured boundaries is inconclusive about transitions.
- Add `TEXTS(t)` when words carry meaning. Run `node core/render/readcheck.mjs ../demo` on the final text. For perspective, add `__legible(t)` and use `node scripts/oneforall.mjs legible ../demo --size 1920x1080`. Inspect actual frames for cropping and overlap.

## Render and sound

For existing footage match source timing, size and crop unless asked to change them. For authored animation follow the style's frame rate, otherwise use 30 fps as a draft. For smoother delivery at the same size choose `--fps 60`. `--final` doubles both dimensions and sets 60 fps. A 1920×1080 page then produces 3840×2160. Check memory before final rendering. Compare a few seconds at final settings first. `--scale 0.5` is a quick preview. Use even output dimensions for H.264.

Export events, align them with the voice and [sound design](sound.md), then pass `--sfx ../demo/mix.wav` to the combined render. A changed mix alone can be applied with `python scripts/render.py --remux ../demo/draft.mp4 --sfx ../demo/mix.wav`, which replaces the file. Keep the original if required. Use native `core/render/mux.sh` for the film pipeline with its own grade and loudness target. Specify the same frame rate at mux. Never attach two final audio mixes.

Inspect the render summary and `.render.json`. Motion sampling averages in linear light. The method does not repair low-frame-rate source footage. For footage capture use [record_footage.py](../scripts/record_footage.py) or [step_record.py](../scripts/step_record.py). Supply `--ref` and `--shots` to verification when appropriate. A missing tool, missing track, failed seek or absent text report is an unchecked result. Inspect the final export directly.
