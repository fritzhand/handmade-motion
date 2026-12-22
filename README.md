# handmade-motion

Animation that doesn't look generated: hand-drawn plans, code-driven motion, paper and ink textures,
clean cutouts, and exports for every platform. Eighteen tools, all running on an Apple Silicon Mac.

![A ball bouncing on a hand-drawn line, on paper](docs/paper-loop.gif)

```
draw ─────► animate ─────────────────► style ───────► clean ──────► post
Excalidraw  anidoodle   Remotion       ComfyUI        rembg         bin/motion post
mg-styles   papercraft  HyperFrames    Open Design    Real-ESRGAN   (9:16, 1:1, 16:9, GIF)
            Lottie      Three.js
            Blender MCP
                  taste checks throughout: Hallmark, unslop
```

Most of this is **driven by Claude through skills**: ask for a self-drawing loop and anidoodle
writes and renders it; ask for a pop-up scene and papercraft builds it. `bin/motion` covers the
command-line steps (cleaning and exporting), and the apps run locally.

## The crew

| Step | Tool | What it's for | How it runs here |
|---|---|---|---|
| draw | [Excalidraw](https://github.com/excalidraw/excalidraw) | Hand-drawn scene plans | excalidraw.com; Claude writes `.excalidraw` files |
| draw | [mg-styles-15](https://github.com/Vincentwei1021/mg-styles-15) | 15 motion styles to pick a look from | `vendor/mg-styles-15` (prompts and rubric) |
| draw | [mflux](https://github.com/filipstrand/mflux) | Painted characters, props and places | `.venv`; see the [guide](docs/character-films.md) |
| voice | [Kokoro](https://github.com/hexgrad/kokoro) and [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Draft narration, checked and timed | `bin/motion narrate` |
| animate | [anidoodle](https://github.com/alexgreensh/anidoodle) | Doodles and loops that draw themselves | skill |
| animate | [papercraft](https://github.com/xikhar/papercraft) | Pop-up paper scenes that fold open | skill |
| animate | [Lottie](https://github.com/airbnb/lottie-web) | Tiny vector animations that play anywhere | npm, plus `@remotion/lottie` |
| animate | [Three.js](https://github.com/mrdoob/three.js) | 3D in the browser | npm |
| animate | [Blender MCP](https://github.com/ahujasid/blender-mcp) | Claude builds 3D scenes in Blender | `.mcp.json` |
| animate | [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML to video; remake any video | npm CLI plus skills |
| animate | [Remotion](https://github.com/remotion-dev/remotion) | React to video | npm plus skills ([licence](https://www.remotion.dev/license): free for individuals and small companies) |
| style | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Node graphs for images and clips | `bin/motion comfy` (Apple GPU) |
| style | [Open Design](https://github.com/nexu-io/open-design) | A local design studio you own | `bin/motion design start` |
| clean | [rembg](https://github.com/danielgatis/rembg) | Background removal | `bin/motion clean` |
| clean | [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | Sharpen and upscale | `bin/motion clean --upscale 2` |
| taste | [Hallmark](https://github.com/Nutlope/hallmark) | Anti-slop design checks | skill |
| taste | [unslop](https://github.com/heydamir/unslop) | Redesign AI-looking screens | Claude Code plugin (global) |

Pinned commits for all of them are in [`crew.toml`](crew.toml); skills are pinned in `skills-lock.json`.

## Set up

```bash
git clone https://github.com/fritzhand/handmade-motion && cd handmade-motion
scripts/setup.sh        # skills, npm, rembg, Real-ESRGAN, ComfyUI, Open Design, mg-styles reference
bin/motion doctor
```

Needs an Apple Silicon Mac, Node 22.12+, ffmpeg, uv, git, and Google Chrome (Remotion renders with it;
see below). Allow about 10 GB of disk, plus the models, which download on first use.
ComfyUI comes without model checkpoints: put them in `vendor/ComfyUI/models/` before generating.

## The demo

`remotion/PaperLoop.tsx`: a Lottie ball bouncing on an ink line, on paper. The lines "boil"
(re-wobble every third frame, like traced cel animation) and a grain layer sits over everything.
That is the whole trick behind "doesn't look AI": imperfection on purpose, held frames, real texture.

```bash
npx remotion render remotion/index.ts PaperLoop out/paper-loop.mp4
bin/motion post out/paper-loop.mp4          # out/post/: 9x16, 1x1, 16x9 MP4s and a looping GIF
bin/motion clean art.png --upscale 2        # out/clean/: transparent PNG, plus a 2x version
bin/motion cutout poses/ --check            # out/cutout/: drawn figures off a plain background
bin/motion narrate examples/narration.json --out out/narration   # voiceover, plus every word's time
npx remotion studio remotion/index.ts       # edit it live
```

## Guides

- [Films with illustrated people](docs/character-films.md): paint a consistent cast, cut it out, and animate it to narration.

## Notes

- **Remotion uses installed Chrome.** Its downloaded headless browser hangs on launch on macOS 26,
  so `remotion.config.ts` points it at `/Applications/Google Chrome.app`
  (override with `REMOTION_BROWSER`).
- **Open Design** needs pnpm; `tools/bin/pnpm` is a two-line shim over Corepack so nothing is installed globally.
- Skills run with full agent permissions. They were read before being added; re-check after `npx skills update`.

## Layout

```
bin/motion            clean, cutout, narrate, post, comfy, design, doctor
docs/                 guides
examples/             a sample narration script
remotion/             the demo film (Remotion + Lottie)
scripts/              setup.sh installs everything; cutout.py and narrate.py sit behind bin/motion
crew.toml             the 18 tools, pinned
skills-lock.json      the project's agent skills, pinned
.claude/skills/ vendor/ tools/ out/ node_modules/ .venv/   installed or generated (ignored)
```

## Licence

The code and guides here are [MIT](LICENSE). The tools are not included: setup downloads each one from
its own project, under its own licence. Check those before commercial work, especially
[Remotion](https://www.remotion.dev/license) (larger companies need a paid licence), ComfyUI and
Blender MCP (GPL-3.0), and any model you download.
