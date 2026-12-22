# Field guide: animation nobody can call AI

The goal is work that reads as made by a person. That comes from choices, not from a tool:
a limited palette, real texture, imperfect lines, held frames, timing with weight, and restraint.

## The loop: draw → animate → style → clean → post

1. **Draw the plan first.** Before any code, sketch the beats as an Excalidraw file (it is JSON; write
   it to `plans/<piece>.excalidraw` and open it at excalidraw.com). One frame per beat, with timing
   notes. Pick a look from `vendor/mg-styles-15/prompts/` and its `rubric.md` and name it in the plan.
2. **Animate with the tool that fits the piece:**
   - a self-drawing doodle, an illustration or a loop with a score → the **anidoodle** skill
   - a paper or pop-up scene, page or game → the **papercraft** skill
   - a film from components, with Lottie inside → **Remotion** (`remotion/`, skills `remotion-*`)
   - HTML, CSS and animation to video, or remaking an existing video → **HyperFrames** (skills `hyperframes*`)
   - a narrated film with illustrated people → painted poses as cut-outs in HyperFrames (`docs/character-films.md`)
   - 3D: in the browser → Three.js; a real scene with lights and cameras → Blender MCP
3. **Style.** Add texture and grade: paper grain, ink edges, boil (re-wobble lines on twos or threes),
   a restrained palette. Use ComfyUI only for textures, plates and backgrounds you then treat by hand,
   never as the finished frame.
4. **Clean.** `bin/motion clean <image>` cuts out backgrounds (rembg). Add `--upscale 2` for
   Real-ESRGAN (`--model drawn` for flat drawn art).
   Figures drawn on a plain background: `bin/motion cutout <image>` keeps the ink lines crisper.
5. **Post.** `bin/motion post <video>` writes 9:16, 1:1 and 16:9 MP4s and a GIF to `out/post/`.

## Taste checks, every time

- Run **Hallmark** over anything with a UI or typography, and **unslop** on screens that look generated.
- Banned tells: purple-to-blue gradients, glow, glossy blobs, gradient text, perfectly even easing,
  everything moving at once, symmetrical layouts with nothing held still.
- Look at the frames you render (extract stills with ffmpeg and read them). Check the first and last
  frame match for loops. Never call a piece done from the exit code alone.

## Rules

- Renders go in `out/` (ignored). Plans, compositions and source art are tracked.
- Remotion renders through installed Chrome (`remotion.config.ts`); don't "fix" that back.
- Pin new tools in `crew.toml` and new skills through `npx skills add` (which writes `skills-lock.json`).
